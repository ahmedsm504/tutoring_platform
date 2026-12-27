"""تركيز الفهرسة على الصفحات اللي بتجيب زيارات.

الموقع فيه 6236 صفحة آية بالعربي و6236 بالإنجليزي و604 صفحة مصحف، وجوجل سايب أغلبها برا الفهرس
(«تم الاكتشاف/الزحف - غير مفهرسة»: حوالي 12 ألف صفحة، 90% منها آيات). الكم ده بيضيع وقت الزحف
على صفحات محدش بيدوّر عليها وبيأخر فهرسة المقالات والإجابات الجديدة.

القاعدة: صفحة الآية (عربي وإنجليزي مع بعض عشان روابط hreflang تفضل سليمة) بتفضل مفتوحة لجوجل
لو الآية مشهورة (ayah.NAMES) أو لو أي نسخة منها ظهرت في البحث ولو مرة (GscVisiblePath: بيتجدد من آخر 6 شهور
ومبيتمسحش منه حاجة، عشان الصفحة اللي ظهرت مرة متتقفلش بعد كده)،
وصفحة المصحف لو ظهرت. الباقي noindex, follow (الروابط بتفضل شغالة) وبرا السايت ماب.

لو مفيش بيانات من Search Console (أول تشغيل، أو السحب واقف) كل الصفحات بتفضل مفتوحة زي الأول.
"""
import re
import time

MIN_ROWS = 200  # أقل من كده يبقى السحب ناقص: منقفلش حاجة
TTL = 6 * 3600
_memo = {'at': None, 'data': None}  # في الذاكرة مش في الكاش: السايت ماب بيسأل 12 ألف مرة
BULK = re.compile(r'^/(?:en/)?quran/(?:(\d+)/(\d+)|page/(\d+))/$')


def reset():
    _memo['at'] = None


def visible():
    """مجموعة المسارات اللي ظهرت في جوجل أو اتفهرست فيه، أو None لو مفيش بيانات كفاية"""
    now = time.monotonic()
    if _memo['at'] is None or now - _memo['at'] > TTL:
        from core.models import GscVisiblePath
        paths = set(GscVisiblePath.objects.values_list('path', flat=True))
        if len(paths) >= MIN_ROWS:
            paths |= indexed_bulk_paths()
            _memo['data'] = paths
        else:
            _memo['data'] = None
        _memo['at'] = now
    return _memo['data']


def indexed_bulk_paths():
    """صفحات الآيات والمصحف اللي فحص Search Console (URL Inspection) لقاها مفهرسة: جوجل اختارها بنفسه،
    فمنقفلهاش noindex حتى لو لسه مجابتش ظهور (من 18 لـ 21 ديسمبر جوجل فهرس آلاف صفحات آيات مرة واحدة)"""
    from urllib.parse import urlsplit
    from core.models import GscUrlStatus
    out = set()
    for url in GscUrlStatus.objects.filter(verdict='PASS').values_list('url', flat=True).iterator(chunk_size=2000):
        path = urlsplit(url).path
        if BULK.match(path):
            out.add(path)
    return out


def _ayah(v, s, a):
    from .ayah import NAMES
    return (s, a) in NAMES or f'/quran/{s}/{a}/' in v or f'/en/quran/{s}/{a}/' in v


def ayah_indexed(s, a):
    v = visible()
    return v is None or _ayah(v, s, a)


def page_indexed(p):
    v = visible()
    return v is None or f'/quran/page/{p}/' in v


def keep(urls):
    """للسايت ماب: نشيل صفحات الآيات والمصحف المقفولة، وأي رابط تاني يفضل"""
    v = visible()
    if v is None:
        return list(urls)
    out = []
    for u in urls:
        m = BULK.match(u)
        if not m or (m.group(3) and u in v) or (m.group(1) and _ayah(v, int(m.group(1)), int(m.group(2)))):
            out.append(u)
    return out
