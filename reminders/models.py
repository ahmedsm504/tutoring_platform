"""تذكير يومي بالإشعارات للي بدأ كورس التجويد أو التسميع أو مسابقة رمضان.
الزائر بيختار الساعة، وبيتبعت مرة واحدة في اليوم بتوقيته هو، ولحد تاريخ نهاية (مفيش تذكير للأبد)."""
from datetime import timedelta

from django.db import models
from django.utils import timezone

DAYS = {'course': 40, 'tasmee': 30, 'weekly': 365}


class Reminder(models.Model):
    KINDS = [('course', 'كورس التجويد'), ('tasmee', 'التسميع اليومي'), ('contest', 'مسابقة رمضان'),
             ('weekly', 'مسابقة الجمعة (كل جمعة)')]

    token = models.TextField('توكن الإشعارات')
    kind = models.CharField('النوع', max_length=10, choices=KINDS)
    lang = models.CharField('اللغة', max_length=2, choices=[('ar', 'عربي'), ('en', 'إنجليزي')], default='ar')
    hour = models.PositiveSmallIntegerField('الساعة بتوقيت الزائر', default=20)
    tz_offset = models.SmallIntegerField('فرق التوقيت (دقايق، زي getTimezoneOffset)', default=-120)
    progress = models.PositiveSmallIntegerField('آخر درس خلّصه', default=0)
    active = models.BooleanField('شغال', default=True)
    expires = models.DateField('آخر يوم')
    last_sent = models.DateField('آخر إرسال', null=True, blank=True)
    sent_count = models.PositiveSmallIntegerField('اتبعت كام مرة', default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'تذكير يومي'
        verbose_name_plural = 'التذكير اليومي'
        unique_together = [('token', 'kind')]

    def __str__(self):
        return f'{self.get_kind_display()} {self.hour}:00'

    def local_now(self, now=None):
        return (now or timezone.now()) - timedelta(minutes=self.tz_offset)

    @staticmethod
    def default_expiry(kind):
        if kind == 'contest':
            from contest.views import competition
            return competition().end_date
        return timezone.localdate() + timedelta(days=DAYS.get(kind, 30))
