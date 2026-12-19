"""IndexNow للصفحات اللي محتواها بيتغير من الكود (الأدوات وصفحات الهبوط وركن الأطفال...).

الصفحات دي مالهاش lastmod في السايت ماب، فـ indexnow_ping كان بيبلّغ بيها أول مرة بس.
لو صفحة اتعدلت في نشر جديد، Bing كان بيلاقيها متغيرة لوحده ويقول «مااتبعتتش بـ IndexNow».
هنا: بعد كل نشر (ومرة كل يوم) بنعرض الصفحات دي جوه السيرفر، وناخد بصمة لنص المحتوى
(العنوان والوصف وجوه <main>)، ولو البصمة اتغيرت بنبلّغ بالرابط ده بس.
"""
import hashlib
import html
import logging
import re
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

# أقسام السايت ماب اللي صفحاتها من الكود ومالهاش lastmod (صغيرة: كام مية صفحة)
SECTIONS = ('static', 'countries', 'courses', 'kids', 'quran-topics', 'quran-tajweed', 'quran-tools', 'jobs')
# صفحة محتواها بيتغير كل يوم (عدّاد رمضان، تحدي اليوم) مانبلّغش بيها أكتر من مرة كل كام يوم
MIN_GAP = timedelta(days=3)
DAILY = timedelta(hours=24)

_MAIN = re.compile(r'<main\b[^>]*>(.*)</main>', re.S | re.I)
_TITLE = re.compile(r'<title[^>]*>(.*?)</title>', re.S | re.I)
_DESC = re.compile(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']*)', re.I)
_NOISE = re.compile(r'<(script|style|noscript|template)\b.*?</\1>', re.S | re.I)


def page_text(content):
    """النص اللي بيهم محركات البحث: العنوان + الوصف + نص <main> (من غير سكربتات ولا روابط CSS/JS)"""
    m = _MAIN.search(content)
    body = _NOISE.sub(' ', m.group(1) if m else content)
    body = re.sub(r'<[^>]+>', ' ', body)
    t = _TITLE.search(content)
    d = _DESC.search(content)
    text = ' '.join([t.group(1) if t else '', d.group(1) if d else '', body])
    return re.sub(r'\s+', ' ', html.unescape(text)).strip()


def fingerprint(content):
    return hashlib.sha1(page_text(content).encode('utf-8')).hexdigest()


def section_paths(sections=SECTIONS):
    from config.urls import sitemaps
    paths = []
    for name in sections:
        cls = sitemaps.get(name)
        if not cls:
            continue
        sm = cls() if isinstance(cls, type) else cls
        for item in sm.items():
            paths.append(sm.location(item) if hasattr(sm, 'location') else item.get_absolute_url())
    return list(dict.fromkeys(paths))


def changed_pages(paths=None, now=None):
    """يرجّع [(url, hash)] للصفحات اللي محتواها اتغير من آخر تبليغ (أو اللي لسه مالهاش بصمة)."""
    from django.test import Client
    from core.models import IndexNowPing

    now = now or timezone.now()
    host = getattr(settings, 'CANONICAL_HOST', 'alagme.com')
    base = getattr(settings, 'CANONICAL_URL', f'https://{host}').rstrip('/')
    client = Client(HTTP_HOST=host)
    paths = section_paths() if paths is None else paths
    rows = {p.url: p for p in IndexNowPing.objects.filter(url__in=[base + p for p in paths])}
    out = []
    for path in paths:
        try:
            r = client.get(path, secure=True)
        except Exception:
            logger.exception('IndexNow fingerprint: فشل عرض %s', path)
            continue
        if r.status_code != 200 or 'noindex' in r.get('X-Robots-Tag', ''):
            continue
        h = fingerprint(r.content.decode('utf-8', 'ignore'))
        url = base + path
        row = rows.get(url)
        if row and row.content_hash == h:
            continue
        if row and row.content_hash and row.pinged_at > now - MIN_GAP:
            continue  # اتبلّغ بيها قريب؛ البصمة القديمة بتفضل فنبلّغ لما المدة تعدّي
        out.append((url, h))
    return out


def run(paths=None):
    from core.indexnow import send_indexnow_batch
    from core.models import IndexNowPing

    todo = changed_pages(paths)
    if not todo:
        return 0
    if not send_indexnow_batch([u for u, _ in todo]):
        return 0
    now = timezone.now()
    for url, h in todo:
        IndexNowPing.objects.update_or_create(url=url, defaults={'pinged_at': now, 'content_hash': h})
    logger.info('IndexNow: %s صفحة محتواها اتغير اتبلّغ بيها', len(todo))
    return len(todo)


def run_if_due(claim):
    """بعد أول طلب في كل نشر جديد، ومرة كل يوم (للمحتوى اللي بيتغير من قاعدة البيانات)"""
    from core.edge_cache import deploy_stamp
    from core.models import IndexNowPing

    stamp = deploy_stamp()
    key = '__scheduler__/indexnow-fp/' + stamp if stamp else ''
    new_deploy = bool(key) and not IndexNowPing.objects.filter(url=key).exists()
    if not new_deploy and not claim('__scheduler__/indexnow-fp', DAILY):
        return None
    if new_deploy:
        if not claim('__scheduler__/indexnow-fp-lock', timedelta(minutes=5)):
            return None
        IndexNowPing.objects.update_or_create(url='__scheduler__/indexnow-fp', defaults={'pinged_at': timezone.now()})
    n = run()
    if key:
        IndexNowPing.objects.filter(url__startswith='__scheduler__/indexnow-fp/').exclude(url=key).delete()
        IndexNowPing.objects.get_or_create(url=key, defaults={'pinged_at': timezone.now()})
    return n
