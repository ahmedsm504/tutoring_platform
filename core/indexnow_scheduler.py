"""تشغيل IndexNow تلقائي كل كام ساعة من جوه السيرفر نفسه (من غير cron).

أول طلب بعد ما تعدّي INTERVAL بيشغّل thread في الخلفية (مابيأخرش الزائر). القفل في قاعدة البيانات
(صف IndexNowPing خاص) فحتى لو فيه أكتر من worker بيشتغل مرة واحدة بس في المدة دي.
كل مرة: الروابط الجديدة/المتعدّلة + دفعة صغيرة من الروابط اللي بقالها أكتر من REFRESH_DAYS ما اتبلّغتش."""
import logging
import threading
import time
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

INTERVAL = timedelta(hours=3)
LOCK_URL = '__scheduler__/indexnow'
GSC_INTERVAL = timedelta(hours=20)
GSC_LOCK_URL = '__scheduler__/gsc-v2'
GSC_RETRY = timedelta(hours=1)
TAFSIR_LOCK_URL = '__scheduler__/quranenc-tafsir'
TAFSIR_INTERVAL = timedelta(hours=24)
TRANSLATION_LOCK_URL = '__scheduler__/quranenc-english'
_next_check = 0.0
_guard = threading.Lock()


def _claim(lock_url=LOCK_URL, interval=INTERVAL):
    """True لو العملية دي هي اللي هتشغّل الدورة الجاية (قفل ذرّي في قاعدة البيانات)"""
    from core.models import IndexNowPing
    now = timezone.now()
    IndexNowPing.objects.get_or_create(url=lock_url, defaults={'pinged_at': now - interval * 2})
    return IndexNowPing.objects.filter(url=lock_url, pinged_at__lt=now - interval).update(pinged_at=now) == 1


def _run():
    from django.core.management import call_command
    from django.db import close_old_connections
    try:
        close_old_connections()
        if _claim():
            # مفيش استيراد تلقائي من يوتيوب (بطلب صاحب الموقع)؛ الفيديوهات بتتضاف من الأدمن أو يدويًا:
            # manage.py sync_youtube_channel
            call_command('indexnow_ping', '--refresh')
    except Exception:
        logger.exception('IndexNow scheduler فشل')
    try:
        # الصفحات اللي من الكود (أدوات، صفحات هبوط، ركن الأطفال) مالهاش lastmod: بعد كل نشر بنقارن
        # بصمة محتواها ونبلّغ IndexNow باللي اتغير بس (Bing كان بيعلّم عليها «مااتبعتتش بـ IndexNow»)
        from core.indexnow_fingerprint import run_if_due
        run_if_due(_claim)
    except Exception:
        logger.exception('IndexNow للصفحات المتعدّلة فشل')
    try:
        # التفسير الميسر من QuranEnc: أول تحميل + التحديث لآخر إصدار (من شروطهم)، كل يوم
        if _claim(TAFSIR_LOCK_URL, TAFSIR_INTERVAL):
            try:
                call_command('sync_quranenc_tafsir')
            except Exception:
                from core.models import IndexNowPing
                IndexNowPing.objects.filter(url=TAFSIR_LOCK_URL).update(
                    pinged_at=timezone.now() - TAFSIR_INTERVAL + timedelta(minutes=15))   # نحاول تاني بعد ربع ساعة
                raise
    except Exception:
        logger.exception('تحديث التفسير من QuranEnc فشل')
    try:
        # ترجمة معاني القرآن الإنجليزي (صحيح إنترناشونال) لصفحات /en/quran/ من QuranEnc بنفس الشروط
        if _claim(TRANSLATION_LOCK_URL, TAFSIR_INTERVAL):
            try:
                call_command('sync_quranenc_tafsir', key='english_saheeh')
            except Exception:
                from core.models import IndexNowPing
                IndexNowPing.objects.filter(url=TRANSLATION_LOCK_URL).update(
                    pinged_at=timezone.now() - TAFSIR_INTERVAL + timedelta(minutes=15))
                raise
    except Exception:
        logger.exception('تحديث الترجمة الإنجليزي من QuranEnc فشل')
    try:
        from core.edge_cache import purge_after_deploy
        purge_after_deploy(_claim)  # نشر جديد: نمسح كاش Cloudflare (الصفحات القديمة بتشاور على CSS/JS قديم)
    except Exception:
        logger.exception('مسح كاش Cloudflare بعد النشر فشل')
    try:
        from core.admin_alerts import announce_deploy
        announce_deploy(_claim)  # إشعار للأدمن: نسخة جديدة اتنشرت (مقالات/إجابات المهام المجدولة وغيرها)
    except Exception:
        logger.exception('إشعار النشر للأدمن فشل')
    try:
        if _claim('__scheduler__/lesson-reminders', timedelta(minutes=3)):
            from core.lesson_reminders import send_due
            send_due()  # تذكير الطلاب بحلقاتهم: قبلها بساعة وقبلها بدقايق
    except Exception:
        logger.exception('تذكير الحلقات فشل')
    try:
        if _claim('__scheduler__/reminders', timedelta(minutes=9)):
            from reminders.dispatch import run as send_reminders
            send_reminders()  # تذكير يومي (الكورس والتسميع والمسابقة) بتوقيت كل زائر
    except Exception:
        logger.exception('التذكير اليومي فشل')
    try:
        from accounts.booking_alerts import notify_abandoned
        notify_abandoned()  # تنبيه الأدمن بالحجوزات اللي وقفت عند الخطوة الأولى
    except Exception:
        logger.exception('تنبيه الحجوزات اللي مكملتش فشل')
    try:
        # محتوى اتغيّر (نشر جديد من GitHub على Railway، مقال جديد، عنوان اتعدّل): نبعت السايت ماب لجوجل
        # فورًا بدل ما نستنى الدورة اليومية. أقصى مرة كل 30 دقيقة.
        from core import gsc
        from core.models import IndexNowPing
        stamp = gsc.content_stamp()
        key = '__scheduler__/gsc-stamp/' + stamp[:150]
        if not IndexNowPing.objects.filter(url=key).exists() and _claim('__scheduler__/gsc-submit', timedelta(minutes=30)):
            gsc.submit_all()
            IndexNowPing.objects.filter(url__startswith='__scheduler__/gsc-stamp/').delete()
            IndexNowPing.objects.create(url=key, pinged_at=timezone.now())
    except Exception:
        logger.exception('إرسال السايت ماب لجوجل بعد تغيير المحتوى فشل')
    try:
        if _claim(GSC_LOCK_URL, GSC_INTERVAL):
            from core import gsc
            try:
                gsc.run()  # جوجل: إعادة إرسال السايت ماب + فحص الفهرسة + تقرير المشاكل
            except Exception:
                # لو فشل (صلاحيات/شبكة) نحاول تاني بعد ساعة بدل ما نستنى يوم كامل
                from core.models import IndexNowPing
                IndexNowPing.objects.filter(url=GSC_LOCK_URL).update(
                    pinged_at=timezone.now() - GSC_INTERVAL + GSC_RETRY)
                raise
    except Exception:
        logger.exception('GSC sync فشل')
    finally:
        close_old_connections()


def maybe_run():
    global _next_check
    if settings.DEBUG or getattr(settings, 'TESTING', False):
        return
    t = time.monotonic()
    if t < _next_check:
        return
    with _guard:
        if t < _next_check:
            return
        _next_check = t + 300  # كل worker بيبص على الأقفال مرة كل 5 دقايق بالكتير (تذكير الحلقات محتاج دقة)
    threading.Thread(target=_run, name='indexnow-scheduler', daemon=True).start()


class IndexNowSchedulerMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            maybe_run()
        except Exception:
            logger.exception('IndexNow scheduler')
        return response
