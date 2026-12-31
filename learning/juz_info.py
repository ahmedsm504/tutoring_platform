"""معلومات صفحة الجزء (/quran/juz/N/): أسئلة شائعة بإجابات محسوبة من بيانات المصحف نفسها
(البداية والنهاية والصفحات والسور ومواضع سجدة التلاوة) + روابط مقالات الجزء المنشورة.

كل رقم هنا جاي من learning.ayah/learning.mushaf (مصحف المدينة)، مفيش رقم مكتوب باليد."""
from functools import lru_cache

from . import ayah, quran


def _words(s, a, n=5):
    w = ayah.plain(s, a).split()
    return ' '.join(w[:n]) + ('…' if len(w) > n else '')


def _seg_label(g, short=False):
    if g['whole']:
        return g['name'] if short else f'سورة {g["name"]} كاملة'
    return f'{"" if short else "سورة "}{g["name"]} من الآية {g["from"]} إلى {g["to"]}'


def _pages(n):
    return f'{n} صفحات' if 3 <= n % 100 <= 10 else f'{n} صفحة'


def _ayat(n):
    """110 آيات و111 آية: التمييز بيتبع آخر جزء في العدد"""
    r = n % 100
    if n > 100 and r in (1, 2):
        return f'{n} آية'
    return quran.ayat_text(n) if n <= 10 else (f'{n} آيات' if 3 <= r <= 10 else f'{n} آية')


@lru_cache(maxsize=30)
def sajdas(j):
    """مواضع سجدة التلاوة في الجزء (علامة ۩ في نص مصحف المدينة): [(رقم السورة، اسمها، رقم الآية)]"""
    out = []
    for g in ayah.juz(j)['segs']:
        out.extend((g['s'], g['name'], n) for n, t in g['verses'] if '۩' in t)
    return out


@lru_cache(maxsize=30)
def faq(j):
    """[(سؤال، جواب)] للجزء j - نفس النص بيتعرض في الصفحة وفي FAQPage"""
    d = ayah.juz(j)
    ordn = f'الجزء {d["ord"]}'
    alias = f' ({d["famous"]})' if d['famous'] else ''
    (s1, a1), (s2, a2) = d['start'], d['end']
    p1, p2 = d['pages']
    pages = p2 - p1 + 1
    start = (f'يبدأ {ordn}{alias} من سورة {d["start_name"]} الآية {a1}: «{_words(s1, a1)}»، '
             f'وينتهي بسورة {d["end_name"]} الآية {a2}')
    if j < 30:
        ns, na = ayah.juz(j + 1)['start']
        start += f'، وبعده يبدأ الجزء {ayah.juz(j + 1)["ord"]} من سورة {quran.surah_name(ns)} الآية {na}.'
    else:
        start += '، وهي آخر آية في المصحف.'
    segs = d['segs']
    if len(segs) == 1:
        surahs = f'{ordn} كله من سورة واحدة: {_seg_label(segs[0])}.'
    else:
        n = len(segs)
        surahs = f'يمر {ordn} على ' + ('سورتين' if n == 2 else f'{n} سور' if n <= 10 else f'{n} سورة')
        short = n > 10
        surahs += ' بالترتيب: ' + ('سورة ' if short else '') + '، '.join(_seg_label(g, short) for g in segs) + '.'
    sj = sajdas(j)
    if not sj:
        sajda = f'لا، ليس في {ordn} موضع سجدة تلاوة في مصحف المدينة.'
    elif len(sj) == 1:
        s, name, a = sj[0]
        sajda = f'نعم، في {ordn} سجدة تلاوة واحدة: سورة {name} الآية {a}، وعليها علامة ۩ في المصحف.'
    else:
        places = ' و'.join(f'سورة {name} الآية {a}' for _, name, a in sj)
        sajda = (f'نعم، في {ordn} {"سجدتا" if len(sj) == 2 else str(len(sj)) + " سجدات"} تلاوة: {places}، '
                 'وعلى كل موضع علامة ۩ في المصحف.')
    return [
        (f'من أين يبدأ {ordn} من القرآن وأين ينتهي؟', start),
        (f'كم صفحة وكم آية في {ordn}؟',
         f'{ordn} {pages} صفحة في مصحف المدينة، من صفحة {p1} إلى صفحة {p2}، وفيه {_ayat(d["ayat"])}.'),
        (f'ما سور {ordn} من القرآن الكريم؟', surahs),
        (f'هل في {ordn} سجدة تلاوة؟', sajda),
    ]


def articles(j):
    """مقالات الجزء المنشورة فعلًا: [(رابط، عنوان، lang)]"""
    from blog.models import Post
    want = [f'juz-{j}-themes-and-summary', 'quran-30-juz-complete-guide', f'juz-{j}-of-the-quran-summary-english']
    rows = dict((s, t) for s, t in Post.objects.indexable().filter(slug__in=want).values_list('slug', 'title'))
    return [(f'/blog/{s}/', rows[s], 'en' if s.endswith('-english') else 'ar') for s in want if s in rows]


def faq_jsonld(j):
    """FAQPage لنفس الأسئلة المعروضة في الصفحة (نص آمن داخل <script>)"""
    import json
    data = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq(j)]}
    return json.dumps(data, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')


def index_faq():
    """أسئلة صفحة فهرس الأجزاء (/quran/juz/) - الأرقام محسوبة من بيانات الأجزاء"""
    from collections import Counter
    from . import mushaf
    sizes = [d['pages'][1] - d['pages'][0] + 1 for d in ayah.juz_list()]
    common, n_common = Counter(sizes).most_common(1)[0]
    longest = max(range(30), key=lambda i: sizes[i])
    return [
        ('كم جزء في القرآن الكريم؟',
         'القرآن الكريم 30 جزءًا، وكل جزء حزبان، فالقرآن 60 حزبًا، وكل حزب أربعة أرباع. '
         f'وفي مصحف المدينة {_pages(mushaf.TOTAL_PAGES)}، وأغلب الأجزاء {common} صفحة ({n_common} جزءًا من 30)، '
         f'وأكثر الأجزاء صفحاتٍ هو الجزء {ayah.juz(longest + 1)["ord"]}: {sizes[longest]} صفحة.'),
        ('ما أسماء أجزاء القرآن بالترتيب؟',
         'يُعرف كل جزء عند الحفاظ بأول كلماته، فالجزء الثاني «سيقول السفهاء» والثالث «تلك الرسل»، '
         'وأشهر الأسماء: جزء قد سمع (28) وجزء تبارك (29) وجزء عمّ (30). '
         'والقائمة في هذه الصفحة فيها اسم كل جزء بالترتيب من الأول إلى الثلاثين، مع أول آية فيه وآخر آية وصفحاته.'),
    ]


def index_jsonld():
    import json
    data = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in index_faq()]}
    return json.dumps(data, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')


def index_articles():
    from blog.models import Post
    want = ['quran-30-juz-complete-guide', 'memorizing-juz-and-hizb-starts', '30-juz-of-the-quran-guide-english']
    rows = dict(Post.objects.indexable().filter(slug__in=want).values_list('slug', 'title'))
    return [(f'/blog/{s}/', rows[s], 'en' if s.endswith('-english') else 'ar') for s in want if s in rows]
