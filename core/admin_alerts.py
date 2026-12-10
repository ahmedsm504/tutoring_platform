"""إشعارات الأدمن بكل حاجة بتحصل في الموقع (على أجهزة الأدمن اللي مفعّلة الإشعارات وهو عامل دخول).

اللي كان موجود قبل كده (في أماكنه): حجز تجريبي جديد، حجز مكملش، سؤال جديد، طلب توظيف، حد خلّص كورس، تنبيهات الشات.
هنا الباقي: تعليق على مقال، إجابة من زائر، إبلاغ على سؤال، مشترك جديد في المسابقة، طلب تعديل موعد،
شكوى على معلمة، المعلمة مدخلتش الحلقة، نسخة جديدة من الموقع اتنشرت (فيها شغل المهام المجدولة)، وخطأ في السيرفر.
كله بيتبعت في الخلفية (مابيأخرش الزائر)، ومحدش من الحاجات دي بيوقف الموقع لو Firebase وقع.
"""
import logging
import os

from django.core.cache import cache
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

logger = logging.getLogger(__name__)
ADMIN = 'https://alagme.com/admin/'


def alert(title, message, url=ADMIN, throttle_key=None, throttle_seconds=0):
    """إشعار للأدمن في الخلفية. throttle_key: نفس النوع مايتبعتش أكتر من مرة في المدة دي"""
    from django.conf import settings
    if getattr(settings, 'TESTING', False) and not getattr(settings, 'ADMIN_ALERTS_IN_TESTS', False):
        return False
    if throttle_key and not cache.add('admin-alert:' + throttle_key, 1, throttle_seconds or 1800):
        return False
    try:
        from accounts.notifications import send_admin_notification, send_in_background
        send_in_background(send_admin_notification, title[:100], message[:230], url)
        return True
    except Exception:
        logger.exception('admin alert')
        return False


def _short(text, n=90):
    text = ' '.join(str(text or '').split())
    return text if len(text) <= n else text[:n - 1] + '…'


# ===== محتوى المدونة والأسئلة =====
@receiver(post_save, sender='blog.Comment')
def on_comment(sender, instance, created, **kwargs):
    if created:
        alert(f'💬 تعليق جديد: {_short(instance.post.title, 50)}',
              f'{instance.author_name}: {_short(instance.content)}', ADMIN + 'blog/comment/?is_approved__exact=0')


@receiver(post_save, sender='qna.CommunityAnswer')
def on_community_answer(sender, instance, created, **kwargs):
    if created and not instance.is_spam:
        who = instance.visitor_name or (instance.answered_by and instance.answered_by.get_username()) or 'زائر'
        alert(f'🗣️ إجابة جديدة من {who}', f'على: {_short(instance.question.title, 60)}\n{_short(instance.answer_text)}',
              ADMIN + f'qna/communityanswer/{instance.pk}/change/')


@receiver(post_save, sender='qna.QuestionReport')
def on_report(sender, instance, created, **kwargs):
    if created:
        alert('🚩 إبلاغ جديد على سؤال', f'{instance.get_report_type_display()}: {_short(instance.question.title, 60)}\n'
              f'{_short(instance.description, 80)}', ADMIN + 'qna/questionreport/?is_resolved__exact=0')


# ===== المسابقة =====
@receiver(post_save, sender='contest.Participant')
def on_participant(sender, instance, created, **kwargs):
    if created:
        extra = ' • موافق نكلمه عن الحلقات ✅' if instance.contact_ok else ''
        alert(f'🏆 مشترك جديد في {_short(instance.competition, 40)}',
              f'{instance.name}{" - " + instance.country if instance.country else ""}{extra}',
              ADMIN + 'contest/participant/')


# ===== إدارة الحلقات =====
@receiver(post_save, sender='core.ScheduleRequest')
def on_schedule_request(sender, instance, created, **kwargs):
    if created:
        alert(f'📅 طلب موعد: {instance.get_request_type_display()}',
              f'الطالب: {instance.student.name} • المعلمة: {instance.teacher.name}', ADMIN + 'core/schedulerequest/')


@receiver(post_save, sender='core.TeacherComplaint')
def on_complaint(sender, instance, created, **kwargs):
    if created:
        alert(f'⚠️ شكوى على المعلمة {instance.teacher.name}', _short(instance.description, 120),
              ADMIN + 'core/teachercomplaint/')


@receiver(pre_save, sender='core.Lesson')
def _remember_lesson_state(sender, instance, **kwargs):
    if instance.pk:
        old = sender.objects.filter(pk=instance.pk).values('status', 'auto_flagged').first() or {}
        instance._old_status = old.get('status')
        instance._old_flag = old.get('auto_flagged')


@receiver(post_save, sender='core.Lesson')
def on_lesson(sender, instance, created, **kwargs):
    changed = getattr(instance, '_old_status', None) != instance.status
    when = instance.scheduled_at.astimezone(__import__('zoneinfo').ZoneInfo('Africa/Cairo')).strftime('%d/%m %I:%M %p')
    if instance.status == 'teacher_absent' and (created or changed):
        alert(f'🔴 المعلمة {instance.teacher.name} محضرتش الحلقة', f'الطالب: {instance.student.name} • {when}',
              ADMIN + f'core/lesson/{instance.pk}/change/')
    elif instance.auto_flagged and not getattr(instance, '_old_flag', False):
        alert('🟠 حلقة عدّت من غير ما تتسجل', f'{instance.teacher.name} مع {instance.student.name} • {when}',
              ADMIN + f'core/lesson/{instance.pk}/change/')


# ===== نشر نسخة جديدة + أخطاء السيرفر =====
def announce_deploy(claim):
    """أول مرة السيرفر يشتغل بعد نشر جديد: إشعار للأدمن برسالة الكوميت (مقالات/إجابات المهام المجدولة، تعديلات...)"""
    from datetime import timedelta

    from django.utils import timezone

    from core.models import IndexNowPing
    sha = (os.environ.get('RAILWAY_GIT_COMMIT_SHA') or '')[:40]
    if not sha:
        return False
    key = '__scheduler__/deploy-alert/' + sha
    if IndexNowPing.objects.filter(url=key).exists() or not claim('__scheduler__/deploy-alert-lock', timedelta(minutes=2)):
        return False
    IndexNowPing.objects.get_or_create(url=key, defaults={'pinged_at': timezone.now()})
    msg = (os.environ.get('RAILWAY_GIT_COMMIT_MESSAGE') or '').strip().splitlines()
    return alert('🚀 تحديث جديد اتنشر على الموقع', _short(msg[0] if msg else sha[:7], 200), 'https://alagme.com/')


class ServerErrorAlertHandler(logging.Handler):
    """خطأ 500 في أي صفحة: إشعار للأدمن (مرة واحدة كل نص ساعة لنفس الصفحة)"""

    def emit(self, record):
        try:
            request = getattr(record, 'request', None)
            path = getattr(request, 'path', '') or ''
            exc = record.exc_info[1] if record.exc_info else None
            what = f'{type(exc).__name__}: {_short(exc, 120)}' if exc else _short(record.getMessage(), 140)
            alert('⚠️ خطأ في الموقع', f'{path}\n{what}', 'https://alagme.com/admin/push-status/',
                  throttle_key='500:' + path[:150], throttle_seconds=1800)
        except Exception:
            pass
