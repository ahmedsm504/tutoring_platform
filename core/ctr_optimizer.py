"""محسّن نسبة النقر التلقائي (بيشتغل لوحده يوميًا بعد سحب بيانات Search Console، من غير ما حد يفتح الأدمن).

الفكرة: صفحة بتظهر في جوجل في الترتيب 3 لـ 15 بمرات ظهور كتير، ونسبة النقر عليها أقل بكتير من المتوقع
لترتيبها، وأهم كلمة بيكتبها الناس مش موجودة في عنوانها → نجرب عنوان جديد يبدأ بكلمة البحث نفسها
(بنفس إملاء المقال)، ونحفظ الأرقام قبل التغيير. بعد 28 يوم (نافذة بيانات جوجل كلها بقت بعد التغيير)
نقارن نسبة النقر بالنسبة للمتوقع لترتيبها: لو اتحسنت 10% أو أكتر العنوان يتثبت، لو لأ يرجع زي ما كان
والكلمة دي ماتتجربش تاني، وبعد 28 يوم نجرّب كلمة بحث تانية للصفحة.

التقييم بيستخدم أرقام الصفحة من يوم بعد التغيير بس (بيانات يومية من Search Console)، مش آخر 28 يوم
المخلوطة بأيام ما قبل التغيير، عشان 15 يوم كفاية للحكم."""
import re
from datetime import timedelta
from urllib.parse import quote, unquote, urlparse

from django.utils import timezone

MIN_IMPRESSIONS = 100
POSITION_RANGE = (2.5, 15)
CTR_RATIO = 0.6          # أقل من 60% من النقر المتوقع لترتيبها = فرصة
TEST_DAYS = 15
RETRY_AFTER_DAYS = 28    # بعد ما التجربة تتحسم وبيانات جوجل (28 يوم) تتنضف من أيام التجربة
MAX_NEW_PER_DAY = 100
IMPROVE_BY = 1.05
BRAND = ('عجمي', 'العجمي', 'agmi', 'alagme', 'alagmi')

_AR_MARKS = re.compile(r'[ً-ٰٟـ]')


def _norm(w):
    w = _AR_MARKS.sub('', (w or '').lower())
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ٱ', 'ا'), ('ة', 'ه'), ('ى', 'ي')):
        w = w.replace(a, b)
    return re.sub(r'[^\w]', '', w)


def _words(s):
    # حروف وتشكيل بس، من غير علامات الترقيم العربي (؟ ، ؛) اللي في نفس النطاق: كانت بتلزق في الكلمة
    # فعنوان التجربة يطلع «... في شهر؟ | مؤسسة العجمي» لمجرد إن العنوان الأصلي فيه «كل شهر؟»
    return re.findall(r"[\w\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED'’-]+", s or '')


def query_covered(query, title):
    qs = [_norm(w) for w in _words(query) if len(_norm(w)) > 2]
    if not qs:
        return True
    t = {_norm(w) for w in _words(title)}
    tn = _norm(title)
    hit = sum(1 for w in qs if w in t or w in tn)
    return hit >= max(1, round(len(qs) * 0.7))


def _top_queries(top_queries):
    return [re.sub(r'\s*\(\d+\)$', '', q).strip() for q in (top_queries or '').split('، ') if q.strip()]


def _top_query(top_queries):
    return (_top_queries(top_queries) or [''])[0]


def usable_query(query, title):
    q = (query or '').strip()
    words = _words(q)
    if not (2 <= len(words) <= 7) or len(q) > 48:
        return False
    if any(b in _norm(q) for b in BRAND):
        return False
    latin_q = bool(re.search(r'[a-z]', q.lower()))
    latin_t = bool(re.search(r'[A-Za-z]', title)) and not re.search(r'[؀-ۿ]', title)
    return latin_q == latin_t  # كلمة إنجليزي لمقال إنجليزي وعربي لعربي


def spell_like_title(query, title):
    """نكتب كلمة البحث بإملاء المقال (الناس بتكتب «للاطفال» والمقال «للأطفال»)"""
    by_norm = {}
    for w in _words(title):
        by_norm.setdefault(_norm(w), w)
    qw, out, i = _words(query), [], 0
    while i < len(qw):  # «al fil» في البحث = «Al-Fil» في العنوان
        pair = _norm(qw[i] + (qw[i + 1] if i + 1 < len(qw) else '')) if i + 1 < len(qw) else None
        if pair and pair in by_norm:
            out.append(by_norm[pair]); i += 2
        else:
            out.append(by_norm.get(_norm(qw[i]), qw[i])); i += 1
    text = ' '.join(out)
    if re.search(r'[a-z]', text) and not re.search(r'[؀-ۿ]', text):
        small = {'a', 'an', 'the', 'of', 'for', 'and', 'in', 'to', 'on', 'with', 'by', 'or'}
        text = ' '.join(w if (i and w.lower() in small) else (w[:1].upper() + w[1:]) for i, w in enumerate(text.split()))
    return text


def build_title(query, post_title):
    from core.templatetags.content_tags import serp_title
    q = spell_like_title(query, post_title)
    base = serp_title(post_title)
    tail = base.split(':', 1)[1].strip() if ':' in base else base
    if query_covered(q, tail):  # الذيل فيه الكلمة أصلًا: ناخد اللي بعده بس
        tail = re.split(r'[،,]', tail, 1)[-1].strip() if re.search(r'[،,]', tail) else ''
    new = f'{q}: {tail}' if tail and _norm(tail) != _norm(q) else q
    if len(new) > 62:
        new = serp_title(new)
    if len(new) > 62:  # الذيل مايتقصش بشكل نضيف: الكلمة + اسم المؤسسة
        latin = bool(re.search(r'[A-Za-z]', q)) and not re.search(r'[\u0600-\u06FF]', q)
        new = f"{q} | {'Al-Agmi Quran Academy' if latin else 'مؤسسة العجمي'}"
    return new


def _ratio(ctr, position):
    from core.gsc import expected_ctr
    return (ctr or 0) / max(0.1, expected_ctr(position))


def _post_for(url):
    from blog.models import Post
    m = re.match(r'^/blog/([^/]+)/$', unquote(urlparse(url).path))
    return Post.objects.filter(slug=m.group(1), status='published').first() if m else None


def _la_date(dt):
    from zoneinfo import ZoneInfo
    return dt.astimezone(ZoneInfo('America/Los_Angeles')).date()


def _index_rows(rows):
    """صفوف (صفحة، تاريخ، نقرات، ظهور، ترتيب) → {رابط مفكوك: [صفوف]}"""
    idx = {}
    for row in rows:
        idx.setdefault(unquote(urlparse(row[0]).path), []).append(row)
    return idx


def _post_change_stats(idx, slug, since):
    """نقرات وظهور وترتيب الصفحة من تاريخ `since` (شامل) بس"""
    clicks = impr = 0
    pos_w = 0.0
    for page, d, cl, im, pos in idx.get(f'/blog/{slug}/', []):
        if d >= since:
            clicks += cl
            impr += im
            pos_w += pos * im
    return clicks, impr, (pos_w / impr if impr else 0)


def evaluate(now=None, write=print, fetch=None):
    """fetch(start_date, end_date) → صفوف يومية من Search Analytics. من غيرها بنقارن بأرقام آخر 28 يوم
    (ومش بنحسم غير التجارب اللي عدّى عليها 28 يوم، لأن الأرقام قبلها مخلوطة بأيام ما قبل التغيير)."""
    from django.db.models import Q
    from core.models import GscPagePerformance, SerpTitleTest
    now = now or timezone.now()
    due = list(SerpTitleTest.objects.select_related('post').filter(
        status=SerpTitleTest.ACTIVE, started_at__lte=now - timedelta(days=TEST_DAYS)))
    idx = None
    if due and fetch:
        try:
            from core.gsc import performance_period
            first = min(_la_date(t.started_at) for t in due) + timedelta(days=1)
            idx = _index_rows(fetch(first, performance_period(1)[1]))
        except Exception as e:  # بدون بيانات يومية منحسمش على أرقام مخلوطة
            write(f'CTR: سحب البيانات اليومية فشل: {e}')
    done = 0
    for t in due:
        slug = t.post.slug  # روابط جوجل محفوظة مشفّرة (%D8..) للعناوين العربي
        if idx is not None:
            clicks, impr, position = _post_change_stats(idx, slug, str(_la_date(t.started_at) + timedelta(days=1)))
            ctr = round(100.0 * clicks / impr, 2) if impr else 0
        else:
            if t.started_at > now - timedelta(days=28):
                continue
            perf = GscPagePerformance.objects.filter(
                Q(url__endswith=f'/blog/{slug}/') | Q(url__endswith=f'/blog/{quote(slug)}/')).first()
            if not perf:
                continue
            impr, ctr, position = perf.impressions, perf.ctr, perf.position
        if impr < 30:
            continue  # لسه مفيش بيانات كفاية: نستنى
        t.result_ctr, t.result_position, t.decided_at = ctr, position, now
        better = _ratio(ctr, position) >= _ratio(t.base_ctr, t.base_position) * IMPROVE_BY
        if better:
            t.status = SerpTitleTest.KEPT
        else:
            t.status = SerpTitleTest.REVERTED
            t.post.serp_title = ''
            t.post.save(update_fields=['serp_title'])
        t.save()
        done += 1
        write(f"CTR: {'✅ اتثبت' if better else '↩️ اترجع'} {t.new_title} ({t.base_ctr}% ← {ctr}%)")
    return done


def start_tests(now=None, write=print, limit=MAX_NEW_PER_DAY):
    from core.models import GscPagePerformance, SerpTitleTest
    from core.templatetags.content_tags import serp_title
    now = now or timezone.now()
    started = 0
    qs = GscPagePerformance.objects.filter(impressions__gte=MIN_IMPRESSIONS, position__gte=POSITION_RANGE[0],
                                           position__lte=POSITION_RANGE[1]).order_by('-opportunity')
    for perf in qs[:2000]:
        if started >= limit:
            break
        if _ratio(perf.ctr, perf.position) >= CTR_RATIO:
            continue  # نسبة النقر كويسة لترتيبها
        if perf.page_status not in ('live', ''):
            continue
        post = _post_for(perf.url)
        if not post or post.serp_title:
            continue
        if post.updated_at and post.updated_at > now - timedelta(days=TEST_DAYS):
            continue  # المقال اتعدل جوه فترة البيانات: أرقامه القديمة مش أساس عادل للمقارنة
        past = list(SerpTitleTest.objects.filter(post=post))
        if any(t.status in (SerpTitleTest.ACTIVE, SerpTitleTest.KEPT) for t in past):
            continue  # فيه تجربة شغالة، أو عنوان نجح واتثبت
        if any((t.decided_at or t.started_at) > now - timedelta(days=RETRY_AFTER_DAYS) for t in past):
            continue
        tried = {_norm(t.query) for t in past}
        current = serp_title(post.title)
        query = next((q for q in _top_queries(perf.top_queries)
                      if _norm(q) not in tried and usable_query(q, post.title) and not query_covered(q, current)), '')
        if not query:
            continue
        new = build_title(query, post.title)
        if not new or _norm(new) == _norm(current) or not query_covered(query, new):
            continue
        SerpTitleTest.objects.create(post=post, query=query, old_title=current, new_title=new,
                                     base_impressions=perf.impressions, base_ctr=perf.ctr,
                                     base_position=perf.position, started_at=now)
        post.serp_title = new
        post.save(update_fields=['serp_title'])
        started += 1
        write(f'CTR: تجربة جديدة «{new}» بدل «{current}» (كلمة البحث: {query})')
    return started


def run(write=print, fetch=None):
    return evaluate(write=write, fetch=fetch), start_tests(write=write)
