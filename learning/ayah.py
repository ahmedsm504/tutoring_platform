"""صفحة لكل آية (/quran/<سورة>/<آية>/) + تفسير السور + البحث عن آية بكلمة (/quran/search/).

المصادر (كلها بتسمح بإعادة النشر على موقع فيه إعلانات):
- نص الآيات المعروض: الرسم العثماني من QuranEnc (learning/quran.py، CC BY-SA 4.0).
- التفسير: التفسير الميسر (مجمع الملك فهد لطباعة المصحف الشريف) من موسوعة القرآن الكريم QuranEnc.com،
  متخزن في قاعدة البيانات (learning.models.TafsirAyah) وبيتحدّث لوحده لآخر إصدار
  (manage.py sync_quranenc_tafsir). شروطهم: النص من غير تعديل، وذكر الناشر والمصدر ورقم الإصدار،
  ومن غير إعلانات غير لائقة (صفحات التفسير مفيهاش إعلانات أصلًا).
- learning/data/quran_search.json.gz: نص المصحف بالرسم الإملائي من غير تشكيل من ويكي مصدر
  (CC BY-SA)، للبحث بس ومش بيتعرض.
"""
import gzip
import json
import re
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path

from . import mushaf, quran

DATA = Path(__file__).resolve().parent / 'data'

TAFSIR_KEY = 'arabic_moyassar'
TAFSIR_NAME = 'التفسير الميسر'
TAFSIR_PUBLISHER = 'مجمع الملك فهد لطباعة المصحف الشريف'
TAFSIR_URL = 'https://quranenc.com/ar/browse/arabic_moyassar'

# أسماء مشهورة لبعض الآيات (الناس بتدوّر بيها)
NAMES = {
    (2, 255): 'آية الكرسي',
    (2, 285): 'خواتيم سورة البقرة',
    (2, 286): 'خواتيم سورة البقرة',
    (2, 282): 'آية الدَّين',
    (24, 35): 'آية النور',
    (21, 87): 'دعوة ذي النون',
    (33, 56): 'آية الصلاة على النبي ﷺ',
}


_QE_LOCAL = {}   # نسخة في ذاكرة العملية: cache.get بيفك تخزين القاموس كله (6236 نص) في كل نداء، وده كان بيبطّأ صفحة السورة


def _qe(key):
    """{'سورة:آية': النص} لترجمة/تفسير من QuranEnc متخزن في قاعدة البيانات، في الكاش ساعة (فاضي لو لسه متزامنش)"""
    import time as _t
    from django.conf import settings
    if getattr(settings, 'TESTING', False):   # التيستات بتغيّر البيانات وتمسح الكاش بنفسها
        return _qe_shared(key)
    hit = _QE_LOCAL.get(key)
    if hit and hit[0] > _t.monotonic():
        return hit[1]
    data = _qe_shared(key)
    _QE_LOCAL[key] = (_t.monotonic() + (600 if data['map'] else 60), data)
    return data


def _qe_shared(key):
    from django.core.cache import cache
    ck = f'tafsir:{key}'
    data = cache.get(ck)
    if data is None:
        from .models import TafsirAyah, TafsirVersion
        v = TafsirVersion.objects.filter(source=key).first()
        rows = TafsirAyah.objects.filter(source=key).values_list('sura', 'aya', 'text')
        data = {'map': {f'{s}:{a}': t for s, a, t in rows}, 'version': v.version if v else ''}
        cache.set(ck, data, 3600 if data['map'] else 300)
    return data


def _tafsir():
    return _qe(TAFSIR_KEY)


def tafsir(s, a):
    """نص التفسير زي ما هو من QuranEnc، أو '' لو التفسير لسه متحمّلش"""
    return _qe(TAFSIR_KEY)['map'].get(f'{s}:{a}', '')


def tafsir_source():
    v = _qe(TAFSIR_KEY)['version']
    return {'name': TAFSIR_NAME, 'publisher': TAFSIR_PUBLISHER, 'url': TAFSIR_URL, 'version': v,
            'text': f'{TAFSIR_NAME}، {TAFSIR_PUBLISHER}، عن موسوعة القرآن الكريم QuranEnc.com'
                    + (f' (الإصدار {v})' if v else '')}


# ترجمة معاني القرآن بالإنجليزي (صحيح إنترناشونال) من QuranEnc لصفحات /en/quran/
TRANSLATION_KEY = 'english_saheeh'
TRANSLATION_URL = 'https://quranenc.com/en/browse/english_saheeh'


def translation(s, a):
    return _qe(TRANSLATION_KEY)['map'].get(f'{s}:{a}', '')


def has_translation():
    return len(_qe(TRANSLATION_KEY)['map']) >= 6236


def translation_source():
    v = _qe(TRANSLATION_KEY)['version']
    return {'url': TRANSLATION_URL, 'version': v,
            'text': 'Translation of the meanings: Saheeh International, via the Noble Quran Encyclopedia QuranEnc.com'
                    + (f' (version {v})' if v else '')}


@lru_cache(maxsize=1)
def _search_raw():
    with gzip.open(DATA / 'quran_search.json.gz', 'rt', encoding='utf-8') as f:
        return json.load(f)


_SMALL = re.compile('[\u06d6-\u06ed]')


def plain(s, a):
    """نص الآية العثماني من غير علامات الوقف والرموز الصغيرة (للوصف والمشاركة)"""
    return re.sub(' +', ' ', _SMALL.sub('', dict(quran.verses(s, a, a))[a])).strip()


def exists(s, a):
    return 1 <= s <= 114 and 1 <= a <= quran.ayah_count(s)


def page_of(s, a):
    """رقم الصفحة في مصحف المدينة (604 صفحة)"""
    return bisect_right(mushaf.PAGE_START, (s, a))


def juz_of(s, a):
    return bisect_right(mushaf.JUZ_FIRST, (s, a))


def prev_ayah(s, a):
    if a > 1:
        return s, a - 1
    if s > 1:
        return s - 1, quran.ayah_count(s - 1)
    return None


def next_ayah(s, a):
    if a < quran.ayah_count(s):
        return s, a + 1
    if s < 114:
        return s + 1, 1
    return None


def url(s, a):
    return f'/quran/{s}/{a}/'


def _clip(text, n):
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(' ', 1)[0]
    return cut + '…'


def info(s, a):
    """كل اللي صفحة الآية محتاجاه"""
    name = quran.surah_name(s)
    meta = quran.index()[s - 1]
    special = NAMES.get((s, a), '')
    p = plain(s, a)
    title = f'{special}: ' if special else ''
    title += f'سورة {name} الآية {a} مكتوبة وتفسيرها'
    tail = ' | تفسيرها الميسر واستماعها بصوت الحصري.'
    desc = _clip(f'سورة {name} الآية {a}: {p}', 158 - len(tail)) + tail
    pv, nx = prev_ayah(s, a), next_ayah(s, a)
    count = meta['count']
    near = [i for i in range(max(1, a - 4), min(count, a + 4) + 1) if i != a]
    return {
        's': s, 'a': a, 'name': name, 'meta': meta, 'special': special,
        'text': dict(quran.verses(s, a, a))[a], 'plain': p, 'tafsir': tafsir(s, a),
        'title': title, 'description': desc,
        'page': page_of(s, a), 'juz': juz_of(s, a),
        'prev': pv and {'s': pv[0], 'a': pv[1], 'name': quran.surah_name(pv[0]), 'url': url(*pv)},
        'next': nx and {'s': nx[0], 'a': nx[1], 'name': quran.surah_name(nx[0]), 'url': url(*nx)},
        'near': near, 'audio': quran.audio_url(quran.DEFAULT_RECITER, s, a),
        'verses': list(quran.verses(s, a, a)),
    }


# ---------------- البحث ----------------
_MARKS = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ]')
_LETTERS = (('آ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('ٱ', 'ا'), ('ى', 'ي'), ('ة', 'ه'), ('ؤ', 'و'), ('ئ', 'ي'))


def norm(text):
    """من غير تشكيل، وتوحيد الألفات والهمزات والتاء المربوطة، وكل الفواصل مسافة واحدة"""
    t = _MARKS.sub('', text or '')
    for x, y in _LETTERS:
        t = t.replace(x, y)
    t = re.sub('[^ء-ي0-9 ]+', ' ', t)
    return re.sub(' +', ' ', t).strip()


@lru_cache(maxsize=1)
def _index():
    rows = []
    for si, verses in enumerate(_search_raw()['spelled'], start=1):
        for ai, x in enumerate(verses, start=1):
            rows.append((si, ai, f' {norm(x)} '))
    return rows


@lru_cache(maxsize=1)
def _surah_names():
    return {norm(m['name']): m['id'] for m in quran.index()}


def lookup_ref(q):
    """«2:255» أو «البقرة 255» أو «سورة البقرة آية 255» → (2, 255) لو موجودة"""
    t = (q or '').strip().translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))
    for ref, name in NAMES.items():
        if norm(t) == norm(name):
            return ref
    m = re.fullmatch(r'(\d{1,3})\s*[:/\-. ]\s*(\d{1,3})', t)
    if m:
        s, a = int(m.group(1)), int(m.group(2))
        return (s, a) if exists(s, a) else None
    m = re.fullmatch(r'(?:سوره\s+)?(.+?)\s+(?:الايه|ايه|اية|الاية)?\s*(\d{1,3})', norm(t))
    if m:
        name = m.group(1).strip()
        s = _surah_names().get(name) or _surah_names().get('ال' + name)
        if s and exists(s, int(m.group(2))):
            return s, int(m.group(2))
    return None


def search(q, limit=100):
    """بيرجع (عدد النتايج كله، أول limit نتيجة). الكلمة لازم تكون حرفين على الأقل."""
    nq = norm(q)
    if len(nq.replace(' ', '')) < 2:
        return 0, []
    total, out = 0, []
    for s, a, x in _index():
        if nq in x:
            total += 1
            if len(out) < limit:
                out.append((s, a))
    idx = quran.index()
    res = [{'s': s, 'a': a, 'name': idx[s - 1]['name'], 'text': dict(quran.verses(s, a, a))[a],
            'url': url(s, a)} for s, a in out]
    return total, res


@lru_cache(maxsize=1)
def surah_pages():
    """حجم كل سورة بالصفحات (تقريبي): عدد حروفها ÷ متوسط حروف الصفحة في مصحف المدينة (604 صفحة)"""
    raw = _search_raw()['spelled']
    sizes = [sum(len(x.replace(' ', '')) for x in v) for v in raw]
    per_page = sum(sizes) / mushaf.TOTAL_PAGES
    return [round(n / per_page, 1) or 0.1 for n in sizes]


@lru_cache(maxsize=1)
def review_units(chunk=3):
    """وحدات المراجعة: السورة القصيرة (4 صفحات أو أقل) وحدة واحدة، والطويلة بتتقسم كل 3 صفحات من المصحف.
    كل وحدة: id ('2:3' مثلًا)، s، from، to، pages (تقريبي)، label"""
    sizes = surah_pages()
    out = []
    for m in quran.index():
        s, count = m['id'], m['count']
        if sizes[s - 1] <= 4:
            out.append({'id': f'{s}', 's': s, 'from': 1, 'to': count, 'pages': sizes[s - 1], 'label': ''})
            continue
        p1, p2 = page_of(s, 1), page_of(s, count)
        starts = [1] + [a for (ss, a) in mushaf.PAGE_START[p1:p2] if ss == s and a > 1]
        pages_list = list(range(p1, p2 + 1))
        k = 0
        for i in range(0, len(starts), chunk):
            a = starts[i]
            b = starts[i + chunk] - 1 if i + chunk < len(starts) else count
            ps = pages_list[i:i + chunk]
            k += 1
            out.append({'id': f'{s}:{k}', 's': s, 'from': a, 'to': b, 'pages': float(len(ps)),
                        'label': f'الآيات {a}–{b} (صفحة {ps[0]}' + (f'–{ps[-1]})' if len(ps) > 1 else ')')})
    return out


# ---------------- تفسير السورة كاملة + صفحات الأجزاء ----------------
def surah_tafsir(n):
    """[(رقم الآية، النص العثماني، التفسير الميسر)] للسورة كلها"""
    return [(a, t, tafsir(n, a)) for a, t in quran.verses(n, 1, quran.ayah_count(n))]


JUZ_FAMOUS = {30: 'جزء عمّ', 29: 'جزء تبارك', 28: 'جزء قد سمع'}
_ORD = ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع', 'العاشر',
        'الحادي عشر', 'الثاني عشر', 'الثالث عشر', 'الرابع عشر', 'الخامس عشر', 'السادس عشر', 'السابع عشر',
        'الثامن عشر', 'التاسع عشر', 'العشرون', 'الحادي والعشرون', 'الثاني والعشرون', 'الثالث والعشرون',
        'الرابع والعشرون', 'الخامس والعشرون', 'السادس والعشرون', 'السابع والعشرون', 'الثامن والعشرون',
        'التاسع والعشرون', 'الثلاثون']


def juz_end(j):
    """آخر آية في الجزء j"""
    if j == 30:
        return 114, 6
    return prev_ayah(*mushaf.JUZ_FIRST[j])


@lru_cache(maxsize=30)
def juz(j):
    """الجزء j: أوله وآخره، صفحاته، واسمه (أول كلمتين فيه)، ومقاطعه سورة سورة"""
    (s1, a1), (s2, a2) = mushaf.JUZ_FIRST[j - 1], juz_end(j)
    segs = []
    for s in range(s1, s2 + 1):
        a = a1 if s == s1 else 1
        b = a2 if s == s2 else quran.ayah_count(s)
        segs.append({'s': s, 'name': quran.surah_name(s), 'from': a, 'to': b,
                     'whole': a == 1 and b == quran.ayah_count(s), 'verses': quran.verses(s, a, b)})
    first_words = 'الم' if j == 1 else ' '.join(_MARKS.sub('', plain(s1, a1)).replace('ٱ', 'ا').split()[:2])
    p1 = mushaf.JUZ_START[j - 1]
    p2 = mushaf.JUZ_START[j] - 1 if j < 30 else mushaf.TOTAL_PAGES
    return {'j': j, 'ord': _ORD[j - 1], 'famous': JUZ_FAMOUS.get(j, ''), 'first_words': first_words,
            'start': (s1, a1), 'end': (s2, a2), 'start_name': quran.surah_name(s1), 'end_name': quran.surah_name(s2),
            'pages': (p1, p2), 'segs': segs, 'ayat': sum(x['to'] - x['from'] + 1 for x in segs)}


@lru_cache(maxsize=64)
def mushaf_page(p):
    """صفحة p من مصحف المدينة: مقاطعها سورة سورة (كل آية بنصها وتفسيرها بيتجاب في القالب)"""
    s1, a1 = mushaf.PAGE_START[p - 1]
    s2, a2 = prev_ayah(*mushaf.PAGE_START[p]) if p < mushaf.TOTAL_PAGES else (114, 6)
    segs = []
    for s in range(s1, s2 + 1):
        a = a1 if s == s1 else 1
        b = a2 if s == s2 else quran.ayah_count(s)
        segs.append({'s': s, 'name': quran.surah_name(s), 'from': a, 'to': b, 'verses': quran.verses(s, a, b)})
    return {'p': p, 'juz': juz_of(s1, a1), 'start': (s1, a1), 'end': (s2, a2), 'segs': segs,
            'names': [g['name'] for g in segs], 'ayat': sum(g['to'] - g['from'] + 1 for g in segs)}


def juz_list():
    return [{k: v for k, v in juz(j).items() if k != 'segs'} for j in range(1, 31)]


# ---------------- المقالات اللي ذكرت كل آية ----------------
_REF_RX = None


def _ref_rx():
    global _REF_RX
    if _REF_RX is None:
        names = sorted((m['name'] for m in quran.index()), key=len, reverse=True)
        _REF_RX = re.compile(r'\[(' + '|'.join(map(re.escape, names)) + r'):\s*(\d+)(?:\s*[-–]\s*(\d+))?\]')
    return _REF_RX


def article_index():
    """{'refs': {'سورة:آية': [id المقال]}, 'posts': {id: (slug, title)}} من مراجع [السورة: N] في المقالات المنشورة.
    بيتحسب مرة كل 12 ساعة (حوالي ثانيتين) ويتخزن في الكاش."""
    from django.core.cache import cache
    key = 'ayah:articles:v1'
    data = cache.get(key)
    if data is None:
        from blog.models import Post
        names = {m['name']: m['id'] for m in quran.index()}
        rx = _ref_rx()
        refs, posts = {}, {}
        qs = Post.objects.filter(status='published').values_list('id', 'slug', 'title', 'content')
        for pid, slug, title, content in qs.iterator():
            seen = set()
            for m in rx.finditer(content or ''):
                s, a = names[m.group(1)], int(m.group(2))
                b = int(m.group(3) or a)
                for x in range(a, min(b, a + 20) + 1):
                    k = f'{s}:{x}'
                    if k not in seen:
                        seen.add(k)
                        refs.setdefault(k, []).append(pid)
            if seen:
                posts[pid] = (slug, title)
        data = {'refs': refs, 'posts': posts}
        cache.set(key, data, 12 * 3600)
    return data


def _post_links(ids, limit):
    from django.urls import reverse
    posts = article_index()['posts']
    return [(reverse('blog_detail', args=[posts[i][0]]), posts[i][1]) for i in ids[:limit] if i in posts]


def articles_for(s, a, limit=5):
    """مقالات ذكرت الآية دي (الأحدث الأول)"""
    ids = sorted(article_index()['refs'].get(f'{s}:{a}', []), reverse=True)
    return _post_links(ids, limit)


def articles_for_surah(s, limit=8):
    """أكتر المقالات اللي استشهدت بآيات السورة"""
    from collections import Counter
    refs = article_index()['refs']
    c = Counter()
    for a in range(1, quran.ayah_count(s) + 1):
        c.update(refs.get(f'{s}:{a}', []))
    return _post_links([i for i, _ in c.most_common()], limit)


def all_urls():
    return [url(m['id'], a) for m in quran.index() for a in range(1, m['count'] + 1)]
