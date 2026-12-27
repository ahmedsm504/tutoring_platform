"""محسّن نسبة النقر التلقائي (بيشتغل لوحده يوميًا بعد سحب بيانات Search Console، من غير ما حد يفتح الأدمن).

نوعين تجارب، والاتنين بيتحسموا بنفس الطريقة:
1) تلقائي: مقال أو سؤال بيظهر في جوجل (الترتيب 1 لـ 20) ونسبة النقر عليه أقل من 80% من المتوقع لترتيبه،
   وأهم كلمة بيكتبها الناس مش موجودة في عنوانه → نجرب عنوان يبدأ بكلمة البحث نفسها (بإملاء الصفحة).
2) مكتوب بالمراجعة (core/data/serp_writer.json): عنوان و/أو وصف جديد لأي صفحة (أداة، صفحة رئيسية، سؤال،
   مقال) بتكتبهم المهام اليومية من كلمات البحث الحقيقية. ده اللي بيكمّل تحسين الصفحة بعد ما تجربة نجحت
   أو لما الكلمة موجودة في العنوان والنقر لسه ضعيف، لحد ما الصفحة توصل للمراكز الأولى.

المقال بيتعدل عنوانه في post.serp_title، وأي صفحة تانية (ووصف المقال) في core.SerpOverride.
بعد 15 يوم نقارن أرقام الأيام اللي بعد التغيير بس (بيانات يومية من Search Console): لو نسبة النقر بالنسبة
لترتيبها اتحسنت 5%، أو الصفحة طلعت مركز كامل لفوق ونسبة النقر نفسها زادت، التغيير يتثبت؛ لو لأ يرجع
اللي كان قبله (آخر عنوان/وصف اتثبت، أو قالب الصفحة الأصلي). الصفحة اللي اتثبت لها تغيير ينفع تتجرب تاني
بعد 14 يوم، واللي اترجعت بعد 28 يوم."""
import json
import re
from datetime import timedelta
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

from django.conf import settings
from django.utils import timezone

MIN_IMPRESSIONS = 60
POSITION_RANGE = (1.0, 20)
CTR_RATIO = 0.8          # أقل من 80% من النقر المتوقع لترتيبها = فرصة
TEST_DAYS = 15
RETRY_AFTER_KEPT = 14    # أيام التجربة نفسها كانت بالعنوان اللي اتثبت، فبيانات الـ28 يوم بتبقى نضيفة بسرعة
RETRY_AFTER_DAYS = 28    # بعد ما تجربة اترجعت: لحد ما بيانات جوجل (28 يوم) تتنضف من أيامها
MAX_NEW_PER_DAY = 100
MAX_WRITER_PER_DAY = 150
WRITER_MIN_IMPRESSIONS = 30
STALE_DAYS = 60          # صفحة ظهورها قليل أوي: نحسم تجربتها بعد شهرين بأي بيانات موجودة
IMPROVE_BY = 1.05
BRAND = ('عجمي', 'العجمي', 'agmi', 'alagme', 'alagmi')
WRITER_FILE = Path(settings.BASE_DIR) / 'core' / 'data' / 'serp_writer.json'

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


def better(base_ctr, base_position, ctr, position):
    """التغيير نجح؟ نسبة النقر أحسن من المتوقع لترتيبها الجديد، أو الصفحة طلعت مركز كامل أو أكتر
    لفوق ونسبة النقر نفسها زادت (المقارنة بالنسبة للمتوقع لوحدها كانت بتعاقب الصفحة لما ترتيبها يتحسن)."""
    if _ratio(ctr, position) >= _ratio(base_ctr, base_position) * IMPROVE_BY:
        return True
    return bool(ctr and position and base_position and position <= base_position - 1
                and ctr >= (base_ctr or 0) * IMPROVE_BY)


_POST = re.compile(r'^/blog/([^/]+)/$')
_QUESTION = re.compile(r'^/questions/question/([^/]+)/$')


def _path_of(url):
    return unquote(urlparse(url).path)


def _target(path):
    """الصفحات اللي ليها عنوان في قاعدة البيانات: ('post', مقال منشور) أو ('question', سؤال معتمد)"""
    m = _POST.match(path)
    if m:
        from blog.models import Post
        post = Post.objects.filter(slug=m.group(1), status='published').first()
        return ('post', post) if post else None
    m = _QUESTION.match(path)
    if m:
        from qna.models import PublicQuestion
        q = PublicQuestion.objects.filter(slug=m.group(1), status='approved').first()
        return ('question', q) if q else None
    return None


def _post_for(url):
    t = _target(_path_of(url))
    return t[1] if t and t[0] == 'post' else None


def _is_latin(text):
    return bool(re.search(r'[A-Za-z]', text or '')) and not re.search(r'[\u0600-\u06FF]', text or '')


def _shown_title(target, override):
    """العنوان اللي ظاهر دلوقتي (من غير اسم الموقع)"""
    from core.templatetags.content_tags import serp_title
    if override and override.title:
        return override.title
    kind, obj = target
    if kind == 'post' and obj.serp_title:
        return obj.serp_title
    return serp_title(obj.title)


def test_path(t):
    if t.path:
        return t.path
    return f'/blog/{t.post.slug}/' if t.post_id else ''


def _perf_for(path):
    from django.db.models import Q
    from core.models import GscPagePerformance
    site = getattr(settings, 'CANONICAL_URL', 'https://alagme.com').rstrip('/')
    urls = {site + path, site + quote(path), 'https://alagme.com' + path, 'https://alagme.com' + quote(path)}
    return GscPagePerformance.objects.filter(Q(url__in=urls)).order_by('-impressions').first()


def _set_override(path, **fields):
    from core.models import SerpOverride
    o = SerpOverride.objects.filter(path=path).first() or SerpOverride(path=path)
    for k, v in fields.items():
        setattr(o, k, v or '')
    if o.title or o.description:
        o.save()
    elif o.pk:
        o.delete()


def _apply(t):
    path = test_path(t)
    if t.post_id:
        if t.new_title:
            t.post.serp_title = t.new_title
            t.post.save(update_fields=['serp_title'])
        if t.new_description:
            _set_override(path, description=t.new_description)
        return
    fields = {}
    if t.new_title:
        fields['title'] = t.new_title
    if t.new_description:
        fields['description'] = t.new_description
    _set_override(path, **fields)


def _previous(t, field):
    """آخر عنوان/وصف اتثبت لنفس الصفحة قبل التجربة دي ('' = قالب الصفحة الأصلي)"""
    from core.models import SerpTitleTest
    qs = SerpTitleTest.objects.filter(status=SerpTitleTest.KEPT, started_at__lt=t.started_at).exclude(pk=t.pk)
    qs = qs.filter(post=t.post) if t.post_id else qs.filter(path=t.path, post__isnull=True)
    prev = qs.exclude(**{field: ''}).order_by('-started_at').first()
    return getattr(prev, field) if prev else ''


def _restore(t):
    path = test_path(t)
    if t.post_id:
        if t.new_title:
            t.post.serp_title = _previous(t, 'new_title')
            t.post.save(update_fields=['serp_title'])
        if t.new_description:
            _set_override(path, description=_previous(t, 'new_description'))
        return
    fields = {}
    if t.new_title:
        fields['title'] = _previous(t, 'new_title')
    if t.new_description:
        fields['description'] = _previous(t, 'new_description')
    _set_override(path, **fields)


def _la_date(dt):
    from zoneinfo import ZoneInfo
    return dt.astimezone(ZoneInfo('America/Los_Angeles')).date()


def _index_rows(rows):
    """صفوف (صفحة، تاريخ، نقرات، ظهور، ترتيب) → {رابط مفكوك: [صفوف]}"""
    idx = {}
    for row in rows:
        idx.setdefault(unquote(urlparse(row[0]).path), []).append(row)
    return idx


def _change_stats(idx, path, since):
    """نقرات وظهور وترتيب الصفحة من تاريخ `since` (شامل) بس"""
    clicks = impr = 0
    pos_w = 0.0
    for page, d, cl, im, pos in idx.get(path, []):
        if d >= since:
            clicks += cl
            impr += im
            pos_w += pos * im
    return clicks, impr, (pos_w / impr if impr else 0)


def evaluate(now=None, write=print, fetch=None):
    """fetch(start_date, end_date) → صفوف يومية من Search Analytics للتجارب اللي عدّى عليها 15–28 يوم.
    التجارب الأقدم من 28 يوم بتتقارن بأرقام آخر 28 يوم (كلها بقت بعد التغيير)."""
    from core.models import SerpTitleTest
    now = now or timezone.now()
    due = list(SerpTitleTest.objects.select_related('post').filter(
        status=SerpTitleTest.ACTIVE, started_at__lte=now - timedelta(days=TEST_DAYS)))
    fresh = [t for t in due if t.started_at > now - timedelta(days=28)]
    idx = None
    if fresh and fetch:
        try:
            from core.gsc import performance_period
            first = min(_la_date(t.started_at) for t in fresh) + timedelta(days=1)
            idx = _index_rows(fetch(first, performance_period(1)[1]))
        except Exception as e:  # بدون بيانات يومية منحسمش على أرقام مخلوطة
            write(f'CTR: سحب البيانات اليومية فشل: {e}')
    done = 0
    for t in due:
        path = test_path(t)
        if not path:
            continue
        if t.started_at > now - timedelta(days=28):
            if idx is None:
                continue
            clicks, impr, position = _change_stats(idx, path, str(_la_date(t.started_at) + timedelta(days=1)))
            ctr = round(100.0 * clicks / impr, 2) if impr else 0
        else:
            perf = _perf_for(path)
            impr, ctr, position = (perf.impressions, perf.ctr, perf.position) if perf else (0, 0, 0)
        stale = t.started_at <= now - timedelta(days=STALE_DAYS)
        if impr < 30 and not stale:
            continue  # لسه مفيش بيانات كفاية: نستنى
        t.result_ctr, t.result_position, t.decided_at = ctr, position or None, now
        if impr >= 30:
            ok = better(t.base_ctr, t.base_position, ctr, position)
        else:  # شهرين والصفحة مابتظهرش تقريبًا: المكتوب بالمراجعة يفضل، والتلقائي يرجع
            ok = t.source == 'writer'
        if ok:
            t.status = SerpTitleTest.KEPT
        else:
            t.status = SerpTitleTest.REVERTED
            _restore(t)
        t.save()
        done += 1
        label = t.new_title or t.new_description[:50]
        write(f"CTR: {'✅ اتثبت' if ok else '↩️ اترجع'} {label} ({t.base_ctr}% ← {ctr}%، ترتيب {t.base_position} ← {round(position or 0, 1)})")
    return done


def _history(path, post, now):
    """(التجارب القديمة للصفحة، هل ممنوع نبدأ تجربة دلوقتي)"""
    from core.models import SerpTitleTest
    qs = SerpTitleTest.objects.filter(post=post) if post else SerpTitleTest.objects.filter(path=path, post__isnull=True)
    past = list(qs)
    for t in past:
        if t.status == SerpTitleTest.ACTIVE:
            return past, True
        wait = RETRY_AFTER_KEPT if t.status == SerpTitleTest.KEPT else RETRY_AFTER_DAYS
        if (t.decided_at or t.started_at) > now - timedelta(days=wait):
            return past, True
    return past, False


def _create(now, perf, **kw):
    from core.models import SerpTitleTest
    t = SerpTitleTest.objects.create(base_impressions=perf.impressions, base_ctr=perf.ctr,
                                     base_position=perf.position, started_at=now, **kw)
    _apply(t)
    return t


def writer_entries(path=None):
    """اقتراحات العناوين والأوصاف المكتوبة بالمراجعة. كل اقتراح بيتجرب مرة واحدة بس."""
    try:
        data = json.loads(Path(path or WRITER_FILE).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    return [e for e in data if isinstance(e, dict)] if isinstance(data, list) else []


def clean_writer_entry(e):
    """(path, title, description, query) أو None لو الاقتراح مش صالح"""
    path = (e.get('path') or '').strip()
    title = ' '.join((e.get('title') or '').split())
    desc = ' '.join((e.get('description') or '').split())
    if not path.startswith('/') or not path.endswith('/') or '?' in path or '#' in path:
        return None
    if not title and not desc:
        return None
    if title and not (15 <= len(title) <= 65):
        return None
    if desc and not (70 <= len(desc) <= 160):
        return None
    return path, title, desc, ' '.join((e.get('query') or '').split())[:200]


def _start_writer(now, write, limit, entries=None):
    from core.models import SerpOverride
    started = 0
    for e in (writer_entries() if entries is None else entries):
        if started >= limit:
            break
        clean = clean_writer_entry(e)
        if not clean:
            continue
        path, title, desc, query = clean
        perf = _perf_for(path)
        if not perf or perf.impressions < WRITER_MIN_IMPRESSIONS or perf.page_status not in ('live', ''):
            continue
        target = _target(path)
        if (path.startswith('/blog/') or path.startswith('/questions/question/')) and not target:
            continue  # مقال/سؤال اتنقل أو اتشال
        if target and target[1].updated_at and target[1].updated_at > now - timedelta(days=TEST_DAYS):
            continue  # المحتوى اتعدل جوه فترة البيانات: نستنى (الاقتراح بيفضل في الملف ويتجرب بعدين)
        post = target[1] if target and target[0] == 'post' else None
        past, blocked = _history(path, post, now)
        if blocked:
            continue
        if any(_norm(t.new_title) == _norm(title) and _norm(t.new_description) == _norm(desc) for t in past):
            continue  # الاقتراح ده اتجرب قبل كده
        override = SerpOverride.objects.filter(path=path).first()
        old_title = _shown_title(target, override) if target else (override.title if override else '')
        old_desc = override.description if override else ''
        if title and _norm(title) == _norm(old_title):
            title = ''
        if desc and _norm(desc) == _norm(old_desc):
            desc = ''
        if not title and not desc:
            continue
        _create(now, perf, post=post, path=path, source='writer', query=query or '-', old_title=old_title[:200],
                new_title=title, old_description=old_desc, new_description=desc)
        started += 1
        write(f'CTR: تجربة مكتوبة «{title or desc[:60]}» لـ {path}')
    return started


def _start_auto(now, write, limit):
    from core.models import GscPagePerformance, SerpOverride
    from core.templatetags.content_tags import serp_title
    started = 0
    qs = GscPagePerformance.objects.filter(impressions__gte=MIN_IMPRESSIONS, position__gte=POSITION_RANGE[0],
                                           position__lte=POSITION_RANGE[1]).order_by('-opportunity')
    for perf in qs[:3000]:
        if started >= limit:
            break
        if _ratio(perf.ctr, perf.position) >= CTR_RATIO:
            continue  # نسبة النقر كويسة لترتيبها
        if perf.page_status not in ('live', ''):
            continue
        path = _path_of(perf.url)
        target = _target(path)
        if not target:
            continue
        kind, obj = target
        if kind == 'post' and obj.serp_title:
            continue  # عنوان اتثبت قبل كده: تحسينه بعد كده بيبقى مكتوب بالمراجعة
        override = SerpOverride.objects.filter(path=path).first()
        if override and override.title:
            continue
        if obj.updated_at and obj.updated_at > now - timedelta(days=TEST_DAYS):
            continue  # الصفحة اتعدلت جوه فترة البيانات: أرقامها القديمة مش أساس عادل للمقارنة
        post = obj if kind == 'post' else None
        past, blocked = _history(path, post, now)
        if blocked:
            continue
        tried = {_norm(t.query) for t in past}
        current = serp_title(obj.title)
        query = next((q for q in _top_queries(perf.top_queries)
                      if _norm(q) not in tried and usable_query(q, obj.title) and not query_covered(q, current)), '')
        if not query:
            continue
        new = build_title(query, obj.title)
        if not new or _norm(new) == _norm(current) or not query_covered(query, new):
            continue
        _create(now, perf, post=post, path=path, query=query, old_title=current, new_title=new)
        started += 1
        write(f'CTR: تجربة جديدة «{new}» بدل «{current}» (كلمة البحث: {query})')
    return started


def start_tests(now=None, write=print, limit=MAX_NEW_PER_DAY, writer_limit=MAX_WRITER_PER_DAY, entries=None):
    now = now or timezone.now()
    return _start_writer(now, write, writer_limit, entries) + _start_auto(now, write, limit)


def run(write=print, fetch=None):
    return evaluate(write=write, fetch=fetch), start_tests(write=write)
