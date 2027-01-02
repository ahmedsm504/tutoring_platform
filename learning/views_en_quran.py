"""صفحات القرآن بالإنجليزي: السورة بالترجمة، صفحة لكل آية، والأجزاء (/en/quran/...).

الترجمة: صحيح إنترناشونال من QuranEnc.com (learning.ayah.translation)، بتتحمّل لقاعدة البيانات
وبتتعرض من غير تعديل مع ذكر المصدر ورقم الإصدار. لحد ما تتحمّل، الصفحات بتعرض العربي بس وبتبقى noindex.
"""
from django.http import Http404
from django.shortcuts import render

from core.en_content import SURAH_EN

from . import ayah, mushaf, quran, seo_focus
from .topics import topics_for, topics_for_surah, BY_SLUG

NAMES_EN = {
    (2, 255): 'Ayat al-Kursi', (2, 285): 'Last two verses of Al-Baqarah', (2, 286): 'Last two verses of Al-Baqarah',
    (2, 282): 'The Verse of Debt', (24, 35): 'The Light Verse (Ayat an-Nur)', (21, 87): 'The Dua of Prophet Yunus',
    (33, 56): 'The Verse of Salawat',
}
JUZ_EN = {30: 'Juz Amma', 29: 'Juz Tabarak', 28: 'Juz Qad Sami'}


def _clip(text, n):
    return text if len(text) <= n else text[:n].rsplit(' ', 1)[0] + '…'


def _clip_words(text, n):
    words = (text or '').split()
    return ' '.join(words[:n]) + ('…' if len(words) > n else '')


def surah_en(n):
    m = quran.index()[n - 1]
    tr, meaning = SURAH_EN[n - 1]
    return dict(m, en=tr, meaning=meaning)


def _key(x):
    """اسم السورة بأي كتابة إنجليزي («Al-Ikhlas»، «al-ikhlas»، «Aal-Imran») → مفتاح موحد للمقارنة"""
    import re
    x = re.sub(r'[^a-z]', '', (x or '').lower())
    for p in ('ash', 'al', 'an', 'at', 'as', 'ar', 'ad', 'az', 'aal'):
        if x.startswith(p) and len(x) > len(p) + 2:
            x = x[len(p):]
            break
    return x.rstrip('h')


def en_surah_articles(n):
    """مقالات المدونة الإنجليزي الخاصة بالسورة: التفسير الكامل وشرح الأطفال (المنشورة بس) → [(رابط، عنوان)]"""
    import re
    from django.core.cache import cache
    key = 'quran:en-articles:v1'
    data = cache.get(key)
    if data is None:
        from django.urls import reverse
        from blog.models import Post
        by_key = {_key(e): i + 1 for i, (e, _) in enumerate(SURAH_EN)}
        data = {}
        posts = Post.objects.filter(status='published', slug__startswith='surah-', slug__endswith='-english')
        for slug, title in posts.values_list('slug', 'title'):
            m = re.fullmatch(r'surah-(.+?)-(full-tafsir|for-kids)-english', slug)
            if m and _key(m.group(1)) in by_key:
                data.setdefault(by_key[_key(m.group(1))], []).append(
                    (0 if m.group(2) == 'full-tafsir' else 1, reverse('blog_detail', args=[slug]), title))
        data = {k: [(u, t) for _, u, t in sorted(v)] for k, v in data.items()}
        cache.set(key, data, 6 * 3600)
    return data.get(n, [])


def en_surah_faq(s, ok):
    """أسئلة شائعة بالإنجليزي من بيانات المصحف نفسها (عدد الآيات، مكية/مدنية، الجزء، الصفحة، الترتيب، السجدة)
    وأول آية بترجمة صحيح إنترناشونال لو متحمّلة. نفس النص في الصفحة وفي FAQPage."""
    n, name, count = s['id'], f'Surah {s["en"]}', s['count']
    idx = quran.index()
    j1, j2 = ayah.juz_of(n, 1), ayah.juz_of(n, count)
    p1, p2 = ayah.page_of(n, 1), ayah.page_of(n, count)
    kind = 'Meccan' if s['type'] == 'meccan' else 'Medinan'
    sajda = [a for a, t in quran.verses(n, 1, count) if '۩' in t]
    order = f'{name} is surah number {n} of the 114 surahs in the order of the Mushaf'
    if 1 < n < 114:
        order += f', after Surah {SURAH_EN[n - 2][0]} and before Surah {SURAH_EN[n][0]}.'
    elif n == 1:
        order += f'. It is the first surah of the Quran, followed by Surah {SURAH_EN[1][0]}.'
    else:
        order += f'. It is the last surah of the Quran, after Surah {SURAH_EN[112][0]}.'
    faq = [
        (f'What does the name {s["en"]} mean?',
         f'{name} ({idx[n - 1]["name"]} in Arabic) is usually translated as “{s["meaning"]}”.'),
        (f'How many verses are in {name}?',
         f'{name} has {count} verse{"s" if count > 1 else ""} (ayat), following the Kufan count used in the '
         'Hafs Mushaf.'),
        (f'Is {name} Meccan or Medinan?', f'{name} is a {kind} surah, according to the Madinah Mushaf.'),
        (f'Which juz is {name} in?', f'{name} is in Juz {j1} of the Quran.' if j1 == j2
         else f'{name} starts in Juz {j1} and ends in Juz {j2}.'),
        (f'What page is {name} on in the Mushaf?', f'In the 604-page Madinah Mushaf, {name} is on page {p1}.'
         if p1 == p2 else f'In the 604-page Madinah Mushaf, {name} runs from page {p1} to page {p2}.'),
        (f'Where does {name} come in the Quran?', order),
        (f'Is there a sajdah (prostration of recitation) in {name}?',
         (f'Yes. {name} has a prostration of recitation at verse {sajda[0]}, marked ۩ in the Madinah Mushaf.'
          if len(sajda) == 1 else f'Yes. {name} has prostrations of recitation at verses '
          + ' and '.join(map(str, sajda)) + ', marked ۩ in the Madinah Mushaf.') if sajda
         else f'No. There is no prostration of recitation in {name} in the Madinah Mushaf.'),
    ]
    first = ayah.translation(n, 1) if ok else ''
    if first:
        faq.append((f'What is the first verse of {name} in English?',
                    f'Verse {n}:1 in the Saheeh International translation: “{first}”'))
    import json
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    return faq, json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c')


def _audio(s, a):
    return quran.audio_url(quran.DEFAULT_RECITER, s, a)


def en_surah(request, n):
    if not 1 <= n <= 114:
        raise Http404
    s = surah_en(n)
    rows = [{'a': a, 'ar': t, 'en': ayah.translation(n, a), 'audio': _audio(n, a)}
            for a, t in quran.verses(n, 1, s['count'])]
    ok = ayah.has_translation()
    first = rows[0]['en'] if ok else ''
    desc = _clip(f'Surah {s["en"]} ({s["meaning"]}) in Arabic with English translation, verse by verse, '
                 f'with audio recitation. {s["count"]} verses.' + (f' “{first}”' if first else ''), 158)
    faq, faq_ld = en_surah_faq(s, ok)
    return render(request, 'en/quran_surah.html', {
        'ar_name': quran.index()[n - 1]['name'], 'faq': faq, 'faq_ld': faq_ld, 'articles': en_surah_articles(n),
        's': s, 'rows': rows, 'ok': ok, 'desc': desc, 'src': ayah.translation_source(),
        'juz': ayah.juz_of(n, 1), 'page': ayah.page_of(n, 1),
        'prev': surah_en(n - 1) if n > 1 else None, 'next': surah_en(n + 1) if n < 114 else None,
        'ALT_URL': f'/quran/{n}/', 'basmala': n not in (1, 9),
        'topics': [(sl, BY_SLUG[sl][2], c) for sl, _, c in topics_for_surah(n)],
    })


def en_ayah(request, n, a):
    if not ayah.exists(n, a):
        raise Http404
    s = surah_en(n)
    tr = ayah.translation(n, a)
    special = NAMES_EN.get((n, a), '')
    pv, nx = ayah.prev_ayah(n, a), ayah.next_ayah(n, a)
    title = (f'{special}: ' if special else '') + f'Surah {s["en"]} {n}:{a} Meaning in English'
    desc = _clip(f'Surah {s["en"]} verse {a} ({n}:{a}) in Arabic with English translation'
                 + (f': “{tr}”' if tr else ', with audio recitation.'), 158)
    near = [i for i in range(max(1, a - 4), min(s['count'], a + 4) + 1) if i != a]
    return render(request, 'en/quran_ayah.html', {
        's': s, 'a': a, 'ar': dict(quran.verses(n, a, a))[a], 'tr': tr, 'special': special, 'title': title,
        'desc': desc, 'audio': _audio(n, a), 'src': ayah.translation_source(), 'near': near,
        'juz': ayah.juz_of(n, a), 'page': ayah.page_of(n, a),
        'prev': pv and {'s': pv[0], 'a': pv[1], 'en': SURAH_EN[pv[0] - 1][0]},
        'next': nx and {'s': nx[0], 'a': nx[1], 'en': SURAH_EN[nx[0] - 1][0]},
        'ALT_URL': f'/quran/{n}/{a}/', 'focus_noindex': not seo_focus.ayah_indexed(n, a),
        'ayah_topics': topics_for(n, a),
        'where': quran.where_label(n, a, lang='en'), 'question_text': _clip_words(tr, 30),
    })


def _juz_en(j):
    d = ayah.juz(j)
    return dict(d, name_en=JUZ_EN.get(j, ''), start_en=SURAH_EN[d['start'][0] - 1][0],
                end_en=SURAH_EN[d['end'][0] - 1][0])


def en_juz_index(request):
    return render(request, 'en/quran_juz_index.html', {'juzs': [_juz_en(j) for j in range(1, 31)],
                                                        'ALT_URL': '/quran/juz/'})


def en_juz(request, j):
    if not 1 <= j <= 30:
        raise Http404
    d = _juz_en(j)
    segs = [dict(g, en=SURAH_EN[g['s'] - 1][0],
                 rows=[{'a': a, 'ar': t, 'en': ayah.translation(g['s'], a)} for a, t in g['verses']])
            for g in d['segs']]
    return render(request, 'en/quran_juz.html', {
        'd': d, 'segs': segs, 'ok': ayah.has_translation(), 'src': ayah.translation_source(),
        'prev': j - 1 if j > 1 else None, 'next': j + 1 if j < 30 else None, 'ALT_URL': f'/quran/juz/{j}/'})


def en_topics(request):
    from . import topics
    return render(request, 'en/quran_topics.html', {'topics': topics.all_topics(), 'ALT_URL': '/quran/topics/'})


def en_topic(request, slug):
    from . import topics
    t = topics.topic(slug, lang='en')
    if not t:
        raise Http404
    for r in t['rows']:
        r['surah_en'] = SURAH_EN[r['s'] - 1][0]
    return render(request, 'en/quran_topic.html', {
        't': t, 'ok': ayah.has_translation(), 'src': ayah.translation_source(),
        'others': [x for x in topics.all_topics() if x['slug'] != slug], 'ALT_URL': f'/quran/topics/{slug}/'})


def _en_ref(q):
    """«2:255» أو «Al-Baqarah 255» أو «surah kahf 10» → (سورة، آية)"""
    import re
    t = q.strip().lower()
    m = re.fullmatch(r'(\d{1,3})\s*[:/\-. ]\s*(\d{1,3})', t)
    if m:
        s, a = int(m.group(1)), int(m.group(2))
        return (s, a) if ayah.exists(s, a) else None
    m = re.fullmatch(r'(?:surah\s+|sura\s+)?([a-z\'\- ]+?)\s*(?:verse\s+|ayah\s+|ayat\s+)?(\d{1,3})', t)
    if m:
        def k(x):
            x = re.sub(r'[^a-z]', '', x.lower())
            for p in ('ash', 'al', 'an', 'at', 'as', 'ar', 'ad', 'az', 'aal'):
                if x.startswith(p) and len(x) > len(p) + 2:
                    x = x[len(p):]
                    break
            return x.rstrip('h')
        name = k(m.group(1))
        for i, (tr, _) in enumerate(SURAH_EN, start=1):
            if name and name == k(tr):
                a = int(m.group(2))
                return (i, a) if ayah.exists(i, a) else None
    return None


def en_search(request):
    """البحث في ترجمة معاني القرآن بالإنجليزي (صحيح إنترناشونال)"""
    import re
    from django.shortcuts import redirect
    q = (request.GET.get('q') or '').strip()[:80]
    if q:
        ref = _en_ref(q)
        if ref:
            return redirect('en_quran_ayah', n=ref[0], a=ref[1])
    total, results = 0, []
    words = [w for w in re.findall(r"[a-z']+", q.lower()) if len(w) > 1]
    if words:
        rx = [re.compile(r'\b' + re.escape(w), re.I) for w in words]
        data = ayah._qe(ayah.TRANSLATION_KEY)['map']
        for m in quran.index():
            for a in range(1, m['count'] + 1):
                t = data.get(f'{m["id"]}:{a}', '')
                if t and all(r.search(t) for r in rx):
                    total += 1
                    if len(results) < 100:
                        results.append({'s': m['id'], 'a': a, 'en': t, 'name': SURAH_EN[m['id'] - 1][0]})
    resp = render(request, 'en/quran_search.html', {
        'q': q, 'total': total, 'results': results, 'ok': ayah.has_translation(),
        'examples': ['patience', 'mercy', 'parents', 'paradise', 'forgive', 'light', '2:255', 'Al-Kahf 10'],
        'ALT_URL': '/quran/search/'})
    if q:
        resp['X-Robots-Tag'] = 'noindex, follow'
    return resp


def all_urls():
    from .topics import TOPICS
    return (['/en/quran/juz/'] + [f'/en/quran/juz/{j}/' for j in range(1, 31)]
            + ['/en/quran/topics/', '/en/quran/search/'] + [f'/en/quran/topics/{t[0]}/' for t in TOPICS]
            + [f'/en/quran/{m["id"]}/' for m in quran.index()]
            + [f'/en/quran/{m["id"]}/{a}/' for m in quran.index() for a in range(1, m['count'] + 1)])
