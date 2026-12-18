"""نص المصحف (الرسم العثماني - موسوعة القرآن الكريم QuranEnc، رخصة CC BY-SA 4.0)
محفوظ كملفات JSON في static/quran، وبنقراه هنا مرة واحدة ونخليه في الذاكرة."""
import json
import re
from functools import lru_cache
from pathlib import Path

from django.conf import settings

QURAN_DIR = Path(settings.BASE_DIR) / 'static' / 'quran'

# المشايخ (أسماء الفولدرات على everyayah.com - كل آية في ملف mp3 لوحدها)
RECITERS = [
    ('Husary_128kbps', 'محمود خليل الحصري'),
    ('Husary_Muallim_128kbps', 'الحصري - المصحف المعلم (للأطفال)'),
    ('Minshawy_Murattal_128kbps', 'محمد صديق المنشاوي'),
    ('Abdul_Basit_Murattal_192kbps', 'عبد الباسط عبد الصمد'),
    ('Alafasy_128kbps', 'مشاري العفاسي'),
    ('Abdurrahmaan_As-Sudais_192kbps', 'عبد الرحمن السديس'),
    ('MaherAlMuaiqly128kbps', 'ماهر المعيقلي'),
    ('Ghamadi_40kbps', 'سعد الغامدي'),
    ('Ali_Jaber_64kbps', 'علي جابر'),
]
DEFAULT_RECITER = 'Husary_128kbps'
RECITER_NAMES = dict(RECITERS)


@lru_cache(maxsize=1)
def index():
    return json.loads((QURAN_DIR / 'index.json').read_text(encoding='utf-8'))


@lru_cache(maxsize=128)
def surah(n):
    n = int(n)
    if not 1 <= n <= 114:
        raise ValueError('رقم سورة غير صحيح')
    return json.loads((QURAN_DIR / f'{n}.json').read_text(encoding='utf-8'))


def surah_name(n):
    return index()[int(n) - 1]['name'] if n else ''


def ayah_count(n):
    return index()[int(n) - 1]['count']


def verses(n, start=1, end=None):
    """[(رقم الآية, النص)]"""
    s = surah(n)
    end = min(end or len(s['verses']), len(s['verses']))
    start = max(1, start or 1)
    return [(i, s['verses'][i - 1]) for i in range(start, end + 1)]


def audio_url(reciter, s, a):
    return f"https://everyayah.com/data/{reciter}/{int(s):03d}{int(a):03d}.mp3"


def _ui_lang():
    from django.utils.translation import get_language
    return (get_language() or 'ar')[:2]


def display_name(n):
    """اسم السورة لصفحات بوابة الطالب: بالعربي، أو بحروف لاتيني لو البوابة بالإنجليزي/الفرنساوي"""
    if not n:
        return ''
    if _ui_lang() in ('en', 'fr'):
        from core.en_content import SURAH_EN
        return SURAH_EN[int(n) - 1][0]
    return surah_name(n)


def display_index():
    """فهرس السور بأسماء display_name (لاختيار السورة في صفحة الاستماع)"""
    if _ui_lang() not in ('en', 'fr'):
        return index()
    return [{**m, 'name': display_name(m['id'])} for m in index()]


def range_label(s, a, b):
    if not s:
        return ''
    lang = _ui_lang()
    if lang in ('en', 'fr'):
        name, whole = display_name(s), (not (a and b) or (a, b) == (1, ayah_count(s)))
        if lang == 'fr':
            return f"Sourate {name} en entier" if whole else (
                f"Sourate {name}, versets {a} à {b}" if a != b else f"Sourate {name}, verset {a}")
        return f"Surah {name} (whole surah)" if whole else (
            f"Surah {name}, verses {a}–{b}" if a != b else f"Surah {name}, verse {a}")
    name = surah_name(s)
    if a and b and (a, b) != (1, ayah_count(s)):
        return f"سورة {name} من الآية {a} إلى {b}" if a != b else f"سورة {name} الآية {a}"
    return f"سورة {name} كاملة"


@lru_cache(maxsize=1)
def _title_patterns():
    import re
    pats = []
    for s in index():
        name = s['name']
        pats.append((len(name), s['id'], name, re.compile(rf'سور[ةه]\s+{re.escape(name)}(?![ء-ي])')))
    pats.sort(reverse=True)  # الأسماء الأطول الأول (عشان «ق» ماتمسكش «القمر» مثلًا)
    return pats


def surah_from_title(title):
    """لو عنوان المقال فيه «سورة X» نرجّع (رقمها، اسمها)، وإلا None."""
    for _, sid, name, rx in _title_patterns():
        if rx.search(title or ''):
            return sid, name
    return None


def surah_articles(n, limit=6):
    """مقالات المدونة الخاصة بالسورة (تفسير، خطة حفظ، تطبيق تجويد...) عشان صفحة السورة تلينك عليها.
    بترجع [(رابط، عنوان)]: المقالات اللي عنوانها عن السورة، وبعدها أقسام الصفحات الشاملة
    (اللي اتجمعت فيها المقالات القصيرة) اللي عنوان القسم فيها عن السورة -> رابط للقسم نفسه."""
    from django.core.cache import cache
    key = f'quran:articles:v2:{n}'
    items = cache.get(key)
    if items is None:
        from django.urls import reverse
        from blog.models import Post
        from core.templatetags.content_tags import toc
        name = index()[n - 1]['name']
        rx = [p for p in _title_patterns() if p[1] == n][0][3]

        def about(text):
            return rx.search(text) and surah_from_title(text) == (n, name)
        posts = list(Post.objects.filter(status='published', content__contains=name).values_list('slug', 'title', 'content'))
        items = [(reverse('blog_detail', args=[s]), t) for s, t, _ in posts if about(t)]
        for s, t, content in posts:
            if len(items) >= limit:
                break
            if about(t):
                continue
            for sid, heading in toc(content):
                if about(heading) and len(items) < limit:
                    items.append((reverse('blog_detail', args=[s]) + f'#{sid}', heading))
        items = items[:limit]
        cache.set(key, items, 6 * 3600)
    return items


def kids_articles():
    """{رقم السورة: (رابط، عنوان)} لشرح السور للأطفال: مقالات «سورة X للأطفال»، وأقسام صفحات
    «شرح سور X إلى Y للأطفال» الشاملة (رابط القسم نفسه) - لفهرس سور الأطفال وروابط صفحات السور."""
    from django.core.cache import cache
    key = 'quran:kids:v2'
    data = cache.get(key)
    if data is None:
        from django.urls import reverse
        from blog.models import Post
        from core.templatetags.content_tags import toc
        data = {}
        qs = list(Post.objects.filter(status='published', slug__endswith='-for-kids').values_list('slug', 'title', 'content'))
        for slug, title, _ in qs:
            hit = surah_from_title(title)
            if hit and hit[0] not in data and slug.startswith('surat-'):
                data[hit[0]] = (reverse('blog_detail', args=[slug]), title)
        for slug, title, content in qs:
            if not title.startswith('شرح سور '):
                continue
            for sid, heading in toc(content):
                hit = surah_from_title(heading)
                if hit and hit[0] not in data:
                    data[hit[0]] = (reverse('blog_detail', args=[slug]) + f'#{sid}', f'سورة {hit[1]} للأطفال')
        cache.set(key, data, 6 * 3600)
    return data


# ---------------------------------------------------------------- أمثلة الكلمات في المقالات
# الأمثلة اللي من غير مرجع زي ﴿نُوحِيهَآ﴾ في مقالات التجويد: بنلاقي أول آية فيها المثال ده بالظبط،
# عشان زرار ▶ يسمّع الآية اللي فيها المثال (core/templatetags/content_tags.ayah_audio).
# الكلمة الواحدة لازم تطابق بالتشكيل وعلامات الضبط (عشان «خَوۡفٍۭ» مثال الإقلاب مايتلخبطش مع «خَوۡفٌ عَلَيۡهِمۡ»)،
# والعبارة اللي فيها كلمتين أو أكتر ممكن تطابق بالحروف بس (اختلاف شكل التنوين مثلًا مش بيغيّر الحكم).
_WAQF = re.compile('[ۖ-ۜ۞۩]')
_DIAC = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭـ࣓-ࣿ]')
_SKEL = (('ٱ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه'), ('ؤ', 'و'), ('ئ', 'ي'), ('ء', ''))


def _exact_form(t):
    import unicodedata
    return re.sub(r'\s+', ' ', _WAQF.sub('', unicodedata.normalize('NFD', t))).strip()


def _skeleton(t):
    import unicodedata
    t = _DIAC.sub('', unicodedata.normalize('NFD', t))
    for a, b in _SKEL:
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()


@lru_cache(maxsize=1)
def _corpus():
    exact, skel, starts_e, starts_s, keys = [], [], [], [], []
    pe = ps = 0
    for m in index():
        for a, text in verses(m['id'], 1, m['count']):
            e, s = f' {_exact_form(text)} ', f' {_skeleton(text)} '
            starts_e.append(pe); starts_s.append(ps); keys.append((m['id'], a))
            exact.append(e); skel.append(s)
            pe += len(e) + 1; ps += len(s) + 1
    return '\n'.join(exact), '\n'.join(skel), starts_e, starts_s, keys


@lru_cache(maxsize=20000)
def locate_example(phrase):
    """(سورة، آية) لأول آية فيها المثال ده، أو None"""
    import bisect
    e = _exact_form(phrase or '')
    if len(_skeleton(e).replace(' ', '')) < 2:
        return None
    ce, cs, se, ss, keys = _corpus()
    for probe in (f' {e} ', f' {e}'):  # كلمة كاملة الأول، وبعدين أول الكلمة
        i = ce.find(probe)
        if i >= 0:
            return keys[bisect.bisect_right(se, i) - 1]
    s = _skeleton(e)
    if ' ' in s:  # عبارة من كلمتين أو أكتر: المطابقة بالحروف كفاية
        i = cs.find(f' {s} ')
        if i >= 0:
            return keys[bisect.bisect_right(ss, i) - 1]
    return None


@lru_cache(maxsize=1)
def _same_text():
    """{نص الآية من غير علامات الوقف: [(سورة، آية)...]} للآيات اللي بتتكرر بنفس النص"""
    groups = {}
    for m in index():
        for a, text in verses(m['id'], 1, m['count']):
            groups.setdefault(_exact_form(text), []).append((m['id'], a))
    return {k: v for k, v in groups.items() if len(v) > 1}


def repeats(s, a):
    """الآيات التانية اللي نصها هو نص الآية دي بالظبط (زي «فبأي آلاء ربكما تكذبان»)، مرتبة بترتيب المصحف"""
    text = _exact_form(dict(verses(s, a, a))[a])
    return [x for x in _same_text().get(text, []) if x != (s, a)]


def where_label(s, a, lang='ar'):
    """«الآية دي في أنهي سورة؟»: نص الإجابة + أماكن تكرارها، لصفحة الآية بالعربي والإنجليزي"""
    rep = repeats(s, a)
    by_surah = {}
    for s2, a2 in [(s, a)] + rep:
        by_surah.setdefault(s2, []).append(a2)
    parts = []
    for s2, ayat in sorted(by_surah.items()):
        ayat = sorted(ayat)
        if lang == 'en':
            from core.en_content import SURAH_EN
            parts.append(f"Surah {SURAH_EN[s2 - 1][0]} ({s2}): verse{'s' if len(ayat) > 1 else ''} "
                         + ', '.join(map(str, ayat)))
        else:
            parts.append(f"سورة {surah_name(s2)}: {'الآيات' if len(ayat) > 1 else 'الآية'} " + '، '.join(map(str, ayat)))
    n = len(rep) + 1
    times_ar = 'مرتين' if n == 2 else (f'{n} مرات' if 3 <= n <= 10 else f'{n} مرة')
    return {'repeats': len(rep), 'total': n, 'times_ar': times_ar, 'places': parts}


def ayat_text(n):
    """«7 آيات» لا «7 آية»: آية واحدة، آيتان، من 3 إلى 10 آيات، وما فوق ذلك آية"""
    try:
        n = int(n)
    except (TypeError, ValueError):
        return f'{n} آية'
    if n == 1:
        return 'آية واحدة'
    if n == 2:
        return 'آيتان'
    return f'{n} آيات' if 3 <= n <= 10 else f'{n} آية'
