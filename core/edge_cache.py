"""كاش Cloudflare للصفحات العامة: الزائر ياخد نسخة جاهزة من أقرب سيرفر لـ Cloudflare بدل ما يستنى Django.

السيرفر هو اللي بيقرر إيه اللي يتخزن (Cloudflare: Cache Rule «Eligible for cache» + Edge TTL «Use cache-control
header if present, bypass if not»، ومن غير كاش لو فيه كوكي sessionid/csrftoken/messages). الصفحة بتتعلّم
`Cache-Control: public, s-maxage=...` بس لو:
- GET/HEAD، والزائر مش عامل دخول ومعندوش كوكي جلسة، والرد 200 ومافيهوش Set-Cookie (يعني مافيهاش CSRF)،
- والمسار من الصفحات العامة اللي في PREFIXES، والصفحة ما اتأثرتش ببلد الزائر (geo) ولا اتعلّمت private،
- ومفتاح Cloudflare متسجل على Railway (CLOUDFLARE_API_TOKEN بصلاحية Cache Purge + CLOUDFLARE_ZONE_ID):
  من غيرهم مفيش مسح للكاش بعد النشر، فمانخزنش أصلًا (الموقع شغال عادي من غير كاش).

بعد كل نشر جديد بنمسح كاش Cloudflare كله (عشان الصفحات المتخزنة بتشاور على ملفات CSS/JS القديمة)،
وبعد تعديل مقال/سؤال بنمسح صفحته. عدد المشاهدات بقى بيتسجل من المتصفح (/hit/...) مش وقت عرض الصفحة.
"""
import json
import logging
import os
import urllib.request
from datetime import timedelta

from django.conf import settings

logger = logging.getLogger(__name__)

API = 'https://api.cloudflare.com/client/v4/zones/{zone}/purge_cache'

# (البادئة، مدة الكاش على Cloudflare بالثواني)
PREFIXES = (
    ('/blog/', 6 * 3600), ('/questions/', 6 * 3600), ('/quran/', 12 * 3600), ('/en/quran/', 12 * 3600),
    ('/adhkar/', 12 * 3600), ('/asma-allah/', 12 * 3600), ('/kids/', 12 * 3600), ('/videos/', 6 * 3600),
    ('/free-tools/', 6 * 3600), ('/ramadan/', 6 * 3600), ('/en/blog/', 6 * 3600), ('/en/questions/', 6 * 3600),
    ('/sitemap', 3600), ('/programs/', 6 * 3600),
)
# Only the Saudi landing page is independent of location and quote data.
EXACT = {'/online-quran/saudi-arabia/': 3600, '/': 3600, '/en/': 3600, '/pricing/': 6 * 3600, '/en/pricing/': 6 * 3600, '/fr/programmes/': 6 * 3600,
         '/online-quran/': 6 * 3600, '/about/': 12 * 3600, '/quality-standards/': 12 * 3600,
         '/editorial-policy/': 12 * 3600, '/tajweed-charts/': 12 * 3600}
NEVER = ('/questions/ask', '/questions/search', '/blog/search', '/hit/', '/csrf/')


def token():
    return os.environ.get('CLOUDFLARE_API_TOKEN', '').strip()


def zone():
    return os.environ.get('CLOUDFLARE_ZONE_ID', '').strip()


def enabled():
    if getattr(settings, 'EDGE_CACHE_FORCE', False):
        return True
    return bool(token() and zone()) and not getattr(settings, 'TESTING', False)


def ttl_for(path):
    if any(path.startswith(n) for n in NEVER):
        return 0
    if path in EXACT:
        return EXACT[path]
    for prefix, ttl in PREFIXES:
        if path.startswith(prefix):
            return ttl
    return 0


def cacheable(request, response):
    if request.method not in ('GET', 'HEAD') or response.status_code != 200:
        return 0
    if response.cookies or response.has_header('Cache-Control') or response.streaming:
        return 0
    if settings.SESSION_COOKIE_NAME in request.COOKIES or 'messages' in request.COOKIES:
        return 0
    user = getattr(request, 'user', None)
    if user is not None and user.is_authenticated:
        return 0
    if hasattr(request, '_geo_country') or getattr(request, '_edge_private', False):
        return 0
    ctype = response.get('Content-Type', '')
    if not (ctype.startswith('text/html') or ctype.startswith('application/xml') or ctype.startswith('text/xml')):
        return 0
    return ttl_for(request.path)


class EdgeCacheMiddleware:
    """لازم يبقى قبل Session/Csrf في MIDDLEWARE (يعني بره منهم) عشان يشوف الكوكيز اللي اتحطت في الرد."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            if enabled():
                ttl = cacheable(request, response)
                if ttl:
                    response['Cache-Control'] = f'public, max-age=0, s-maxage={ttl}, stale-while-revalidate=600'
        except Exception:
            logger.exception('edge cache header')
        return response


def _purge(payload):
    if not (token() and zone()):
        return False
    req = urllib.request.Request(API.format(zone=zone()), data=json.dumps(payload).encode(), method='POST',
                                 headers={'Authorization': f'Bearer {token()}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            ok = json.loads(r.read().decode()).get('success', False)
            if not ok:
                logger.warning('Cloudflare purge failed: %s', payload)
            return ok
    except Exception:
        logger.exception('Cloudflare purge error')
        return False


def purge_all():
    return _purge({'purge_everything': True})


def purge_urls(paths):
    """مسح صفحات معينة (أقصى 30 رابط في الطلب الواحد عند Cloudflare)"""
    base = 'https://alagme.com'
    files = sorted({p if p.startswith('http') else base + p for p in paths if p})
    ok = True
    for i in range(0, len(files), 30):
        ok = _purge({'files': files[i:i + 30]}) and ok
    return ok


def purge_in_background(paths):
    if not (token() and zone()) or getattr(settings, 'TESTING', False):
        return
    import threading
    threading.Thread(target=purge_urls, args=(list(paths),), daemon=True).start()


def deploy_stamp():
    return (os.environ.get('RAILWAY_GIT_COMMIT_SHA') or os.environ.get('RAILWAY_DEPLOYMENT_ID') or '')[:40]


def purge_after_deploy(claim):
    """أول مرة السيرفر يشتغل بعد نشر جديد: نمسح كاش Cloudflare كله (مرة واحدة لكل نشر)."""
    stamp = deploy_stamp()
    if not stamp or not (token() and zone()):
        return False
    from django.utils import timezone
    from core.models import IndexNowPing
    key = '__scheduler__/cf-purge/' + stamp
    if IndexNowPing.objects.filter(url=key).exists() or not claim('__scheduler__/cf-purge-lock', timedelta(minutes=2)):
        return False
    if purge_all():
        IndexNowPing.objects.get_or_create(url=key, defaults={'pinged_at': timezone.now()})
        return True
    return False
