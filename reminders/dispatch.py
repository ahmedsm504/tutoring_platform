"""بيتشغل من core/indexnow_scheduler كل 10 دقايق تقريبًا (بقفل في قاعدة البيانات): يبعت لكل تذكير جه ميعاده
النهارده بتوقيت صاحبه ومتبعتش قبل كده النهارده. الرسايل المتشابهة بتتبعت مع بعض."""
import logging
from collections import defaultdict

from django.db.models import F
from django.utils import timezone

from .models import Reminder

log = logging.getLogger(__name__)


def message(r, local_date):
    """(عنوان، نص، رابط) أو None لو مفيش حاجة تتبعت"""
    en = r.lang == 'en'
    if r.kind == 'course':
        from courses import tajweed
        day = r.progress + 1
        les = tajweed.lesson(day, 'en' if en else 'ar')
        if not les:
            return None
        if les['kind'] == 'final':
            if en:
                return ('Last day of the Tajweed course 🎓', 'Your final test is waiting, and then your certificate in your name.', les['url'])
            return ('آخر يوم في كورس التجويد 🎓', 'الاختبار النهائي مستنيك، وبعده شهادتك باسمك.', les['url'])
        if en:
            return (f'Day {day}: {les["title"]}', 'Your Tajweed lesson is ready: 10 minutes and you are done ✨', les['url'])
        return (f'اليوم {day}: {les["title"]}', 'درس التجويد بتاعك جاهز: 10 دقايق وتخلّصه ✨', les['url'])
    if r.kind == 'tasmee':
        if en:
            return ('Revise your memorization today 🎙️', 'Two minutes to recite the last page you memorized. The tool tells you if you miss a word.',
                    '/en/quran/memorization-test/')
        return ('سمّع وردك النهارده 🎙️', 'دقيقتين تسمّع فيهم آخر صفحة حفظتها، والأداة هتقولك لو نسيت كلمة.', '/quran/tasmee/')
    if r.kind == 'weekly':
        if local_date.weekday() != 4:  # الجمعة بس
            return None
        if en:
            return ('The Friday family quiz is ready 🎁', '7 new questions for the whole family. Who will get them all right?', '/en/quiz/')
        return ('مسابقة الجمعة العائلية جاهزة 🎁', '7 أسئلة جديدة للعيلة كلها من القرآن والتجويد والحكايات. مين هياخد الدرجة النهائية؟', '/quiz/')
    if r.kind == 'contest':
        from contest.views import competition
        comp = competition()
        day = comp.today_index(local_date)
        if not 1 <= day <= comp.days:
            return None
        return (f'اليوم {day} من مسابقة رمضان 🌙', f'ورد اليوم و3 أسئلة من الجزء {min(day, 30)} مستنيينك.', '/ramadan/competition/me/')
    return None


def run(now=None, send=None):
    """بيرجع عدد التذكيرات اللي اتبعتت"""
    if send is None:
        from accounts.notifications import _send as send
    now = now or timezone.now()
    groups, sent_ids = defaultdict(list), defaultdict(list)
    for r in Reminder.objects.filter(active=True):
        local = r.local_now(now)
        today = local.date()
        if today > r.expires or (r.kind == 'course' and r.progress >= 30):
            Reminder.objects.filter(pk=r.pk).update(active=False)
            continue
        if r.last_sent == today or not r.hour <= local.hour <= 23:
            continue
        msg = message(r, today)
        if not msg:
            continue
        groups[msg].append(r.token)
        sent_ids[msg].append((r.pk, today))
    total = 0
    for msg, tokens in groups.items():
        try:
            send(tokens, *msg)
        except Exception:
            log.exception('إرسال التذكير اليومي فشل')
            continue
        for pk, today in sent_ids[msg]:
            Reminder.objects.filter(pk=pk).update(last_sent=today, sent_count=F('sent_count') + 1)
        total += len(tokens)
    _drop_dead_tokens()
    return total


def _drop_dead_tokens():
    """التوكنات اللي FCM قال إنها ماتت بتتمسح من FCMToken (accounts.notifications._cleanup)، فنوقف تذكيراتها"""
    try:
        from accounts.models import FCMToken
        alive = set(FCMToken.objects.values_list('token', flat=True))
        for r in Reminder.objects.filter(active=True).only('pk', 'token'):
            if r.token not in alive:
                Reminder.objects.filter(pk=r.pk).update(active=False)
    except Exception:
        log.exception('تنظيف التذكيرات فشل')
