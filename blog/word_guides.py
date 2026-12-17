"""Reading guides for comparing the context of a word across verses.

Build from the local Uthmani edition. Only the lookup key loses vowel marks.
Do not infer roots, meanings, or an occurrence count for other spellings.
"""
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations

from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.http import Http404
from django.shortcuts import render

from learning import ayah, quran

# Preserve dagger alif when grouping, e.g. كِتَٰب and كُتُب are different.
_MARKS = re.compile('[^ء-غف-يٱٰ]')
_STOPS = re.compile('[ۖ-ۜ۞۩]')


# The URL stays tied to the first verse and word position even as new guides are added.
COMPANIONS = {
    'nabudu-six-contexts': ('1-5-2', 'نَعْبُدُ', 'ستة مواضع', 'blue'),
    'mustaqeem-isra-shuara-practice': ('1-6-3', 'المُسْتَقِيم', 'الإسراء والشعراء', 'amber'),
    'anamta-baqarah-40-47-122': ('1-7-3', 'أَنْعَمْتُ', 'متشابهات البقرة', 'teal'),
}


def _key(token):
    return _MARKS.sub('', token).replace('ٱ', 'ا')


@dataclass(frozen=True)
class Example:
    s: int
    a: int
    i: int
    tokens: tuple
    words: tuple
    position: int

    @property
    def name(self):
        return quran.surah_name(self.s)

    @property
    def original(self):
        return self.tokens[self.i]

    @property
    def form(self):
        return _STOPS.sub('', self.tokens[self.i])

    @property
    def before(self):
        return ' '.join(self.tokens[:self.i])

    @property
    def after(self):
        return ' '.join(self.tokens[self.i + 1:])

    @property
    def previous_word(self):
        return self.words[self.position - 1] if self.position else ''

    @property
    def following_word(self):
        return self.words[self.position + 1] if self.position + 1 < len(self.words) else ''

    @property
    def audio(self):
        return quran.audio_url(quran.DEFAULT_RECITER, self.s, self.a)

    def side(self, direction):
        if direction == 1:
            return self.words[self.position + 1:]
        return self.words[:self.position][::-1]


@dataclass(frozen=True)
class Guide:
    code: str
    word: str
    examples: tuple
    surahs: int
    search_forms: tuple

    @property
    def indexable(self):
        # Short sets remain available as exercises without competing in search.
        return len(self.examples) >= 5 and self.surahs >= 3


@lru_cache(maxsize=1)
def library():
    groups = defaultdict(list)
    for n in range(1, 115):
        for a, text in quran.verses(n):
            tokens = tuple(text.split())
            indices = [i for i, word in enumerate(tokens) if _key(word)]
            words = tuple(_STOPS.sub('', tokens[i]) for i in indices)
            for pos, i in enumerate(indices):
                key = _key(tokens[i])
                if len(key) >= 4:
                    groups[key].append(Example(n, a, i, tokens, words, pos))

    guides, by_verse, seen = {}, defaultdict(list), set()
    for key, rows in groups.items():
        if not 3 <= len(rows) <= 32:
            continue
        refs = tuple((r.s, r.a) for r in rows)
        surahs = len({r.s for r in rows})
        if surahs < 2 or len(set(refs)) != len(rows) or refs in seen:
            continue
        contexts = {(r.side(-1)[:2], r.side(1)[:2]) for r in rows}
        if len(contexts) < 3:
            continue
        seen.add(refs)
        first = rows[0]
        code = f'{first.s}-{first.a}-{first.position + 1}'
        word = Counter(r.form for r in rows).most_common(1)[0][0]
        aliases = (ayah.norm(key), ayah.norm(key.replace('ٰ', 'ا')))
        guide = Guide(code, word, tuple(rows), surahs, aliases)
        guides[code] = guide
        for ref in refs:
            by_verse[ref].append(guide)
    return guides, dict(by_verse)


def for_verse(n, a):
    return library()[1].get((n, a), ())[:5]


def _contrast(rows):
    """Prefer the closest pair, then show exactly where the continuations diverge."""
    best = None
    best_score = None
    for left, right in combinations(rows, 2):
        for direction in (1, -1):
            x, y = left.side(direction), right.side(direction)
            if not x or not y:
                continue
            for offset, (one, two) in enumerate(zip(x, y)):
                if _key(one) != _key(two):
                    score = (offset, left.s != right.s, direction == 1)
                    if best_score is None or score > best_score:
                        best_score = score
                        best = dict(left=left, right=right, forward=direction == 1, step=offset + 1,
                                    one=one, two=two)
                    break
    return best


def matching_guides(term):
    needle = ayah.norm(term)
    if term and not needle:
        return []
    matches = (g for g in library()[0].values() if any(needle in k for k in g.search_forms))
    return sorted(matches, key=lambda g: (needle not in g.search_forms, g.search_forms[0], g.code))


def _openings(rows):
    """Shortest distinctive verse openings in this lesson, capped at five words."""
    starts = [tuple(_key(word) for word in r.words[:5]) for r in rows]
    counts = Counter(seq[:i] for seq in starts for i in range(1, len(seq) + 1))
    for row, seq in zip(rows, starts):
        size = next((i for i in range(1, len(seq) + 1) if counts[seq[:i]] == 1), None)
        yield row, ' '.join(row.words[:size]) if size else ''


def word_list(request):
    guides = library()[0]
    term = request.GET.get('q', '').strip()[:60]
    rows = matching_guides(term)
    try:
        page = Paginator(rows, 48).page(request.GET.get('page', 1))
    except (EmptyPage, PageNotAnInteger):
        raise Http404
    from .models import Post
    articles = Post.objects.published().filter(slug__in=COMPANIONS).only('slug', 'title')
    return render(request, 'blog/word_list.html', {
        'articles': articles if not term and page.number == 1 else [],
        'guides': page, 'term': term, 'total': len(guides),
        'starters': [(g.code, g.word) for g in list(guides.values())[:5]],
        'pages': page.paginator.get_elided_page_range(page.number, on_each_side=2),
    })


def word_detail(request, code):
    guides, by_verse = library()
    guide = guides.get(code)
    if not guide:
        raise Http404
    rows = guide.examples
    contrast = _contrast(rows)
    openings = list(_openings(rows))
    forms = Counter(r.form for r in rows)
    # A repeated neighbour is a useful cue to widen the recall window.
    common = Counter(r.following_word for r in rows if r.following_word).most_common(1)
    match = [r for r in rows if common and r.following_word == common[0][0]]
    companion = None
    slug = next((slug for slug, info in COMPANIONS.items() if info[0] == code), None)
    if slug:
        from .models import Post
        companion = Post.objects.published().filter(slug=slug).only('slug', 'title').first()
    related = Counter(g.code for r in rows for g in by_verse[r.s, r.a] if g.code != code)
    title = f'مواضع «{guide.word}» في القرآن وتدريب على تمييز الآيات'
    description = (f'قارن «{guide.word}» في {rows[0].name} {rows[0].a} و{rows[-1].name} {rows[-1].a} '
                   f'ضمن {len(rows)} موضعًا في هذا الدرس. استمع إلى التلاوة واختبر حفظك من سياق الآيات.')
    return render(request, 'blog/word_detail.html', {
        'guide': guide, 'rows': rows, 'contrast': contrast, 'forms': forms.most_common(),
        'openings': openings, 'distinct': sum(bool(text) for _, text in openings),
        'title': title, 'description': description, 'companion': companion,
        'match': match if len(match) >= 2 else [],
        'endings': [r for r in rows if not r.following_word],
        'related': [guides[k] for k, _ in related.most_common(5)],
    })
