"""تذكير الطلاب بحلقاتهم: إشعار على الموبايل/المتصفح قبل الحلقة بساعة تقريبًا، وتاني قبلها بدقايق.

- بيشتغل من الـ scheduler (core/indexnow_scheduler.py) كل كام دقيقة، والقفل في قاعدة البيانات.
- reminder_stage على الحلقة: 0 = لسه، 1 = اتبعت تذكير الساعة، 2 = اتبعت تذكير «قربت تبدأ».
  بنحجز المرحلة الأول (update ذرّي) وبعدين نبعت، فمفيش تذكير بيتكرر حتى لو في أكتر من worker.
- بيوصل بس للطلاب اللي فاتحين بوابة الطالب ومفعّلين الإشعارات (FCMToken مربوط بحسابهم).
"""
import logging
from datetime import timedelta

from django.utils import timezone

logger = logging.getLogger(__name__)

EARLY_WINDOW = (30, 70)   # تذكير «بعد ساعة تقريبًا»: لو فاضل بين 30 و70 دقيقة
SOON_WINDOW = (0, 30)     # تذكير «قربت تبدأ»: آخر نص ساعة
URL = '/student-portal/'


def _minutes_text(m):
    m = max(1, int(round(m / 5.0)) * 5) if m > 7 else max(1, int(m))
    if m >= 55:
        return 'ساعة'
    if m == 1:
        return 'دقيقة'
    if m == 2:
        return 'دقيقتين'
    return f'{m} دقيقة' if m > 10 else f'{m} دقايق'


def _minutes_text_latin(m, lang):
    m = max(1, int(round(m / 5.0)) * 5) if m > 7 else max(1, int(m))
    if lang == 'fr':
        return '1 heure' if m >= 55 else ('1 minute' if m == 1 else f'{m} minutes')
    return '1 hour' if m >= 55 else ('1 minute' if m == 1 else f'{m} minutes')


# التذكير بلغة بوابة الطالب (Student.portal_language)
_LATIN = {
    'en': (('⏰ Class reminder', 'Your class{with_t} starts in {when}. Get your Mushaf and a quiet place ready 🌿'),
           ('🔔 Your class is about to start', 'Your class{with_t} starts in {when}. Open the student portal and be ready.'),
           ' with teacher {name}'),
    'fr': (('⏰ Rappel de cours', 'Votre cours{with_t} commence dans {when}. Préparez votre Mushaf et un endroit calme 🌿'),
           ('🔔 Votre cours va commencer', 'Votre cours{with_t} commence dans {when}. Ouvrez l’espace élève et soyez prêt.'),
           ' avec l’enseignante {name}'),
}


def _message(lesson, stage, minutes):
    teacher = (lesson.teacher.name or '').split()[0] if lesson.teacher_id and lesson.teacher.name else ''
    lang = getattr(lesson.student, 'portal_language', 'ar') or 'ar'
    if lang in _LATIN:
        early, soon, with_tpl = _LATIN[lang]
        title, body = early if stage == 1 else soon
        with_t = with_tpl.format(name=teacher) if teacher else ''
        return title, body.format(with_t=with_t, when=_minutes_text_latin(minutes, lang))
    with_t = f' مع المعلمة {teacher}' if teacher else ''
    if stage == 1:
        return ('⏰ تذكير بالحلقة', f'حلقتك{with_t} بعد {_minutes_text(minutes)}. جهّز المصحف ومكان هادي 🌿')
    return ('🔔 الحلقة قربت تبدأ', f'حلقتك{with_t} بتبدأ بعد {_minutes_text(minutes)}. افتح بوابة الطالب وخليك جاهز.')


def send_due(now=None, send=None):
    """يبعت التذكيرات اللي جه وقتها. بيرجّع عدد الإشعارات اللي اتبعتت."""
    from core.models import Lesson
    if send is None:
        from accounts.notifications import send_user_notification as send
    now = now or timezone.now()
    lessons = (Lesson.objects.filter(status='scheduled', scheduled_at__gt=now,
                                     scheduled_at__lte=now + timedelta(minutes=EARLY_WINDOW[1]),
                                     reminder_stage__lt=2, student__user__isnull=False,
                                     student__user__fcm_tokens__isnull=False)
               .select_related('student__user', 'teacher').distinct())
    sent = 0
    for lesson in lessons:
        minutes = (lesson.scheduled_at - now).total_seconds() / 60
        stage = 2 if minutes <= SOON_WINDOW[1] else 1
        if stage <= lesson.reminder_stage:
            continue
        # نحجز المرحلة الأول: لو worker تاني سبقنا، مانبعتش تاني
        if not Lesson.objects.filter(pk=lesson.pk, reminder_stage__lt=stage).update(reminder_stage=stage):
            continue
        title, body = _message(lesson, stage, minutes)
        try:
            send([lesson.student.user], title, body, url=URL, tag=f'lesson-{lesson.pk}')
            sent += 1
        except Exception:
            logger.exception('تذكير الحلقة فشل: %s', lesson.pk)
    return sent
