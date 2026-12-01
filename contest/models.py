"""مسابقة رمضان القرآنية: تسجيل من غير حساب (رابط سري للمتسابق)، مهام يومية، نقاط ولوحة شرف."""
import secrets
from datetime import date, timedelta

from django.db import models
from django.utils import timezone

READING = [('juz', 'قريت جزء كامل'), ('half', 'قريت نص جزء'), ('quarter', 'قريت ربع جزء'), ('page', 'قريت صفحة أو أكتر'), ('none', 'مقريتش النهارده')]
READING_POINTS = {'juz': 10, 'half': 6, 'quarter': 3, 'page': 1, 'none': 0}
QUIZ_POINTS = 5
TASMEE_POINTS = 3
GRACE_DAYS = 1          # سؤال اليوم يفضل متاح يوم كمان (فرق التوقيت بين الدول)
CERT_DAYS = 20          # أقل عدد أيام لشهادة المشاركة


def new_token():
    return secrets.token_urlsafe(16)


class Competition(models.Model):
    slug = models.SlugField('المعرّف', unique=True)
    title = models.CharField('العنوان', max_length=120)
    start_date = models.DateField('أول يوم (أول رمضان)', help_text='عدّله بعد رؤية الهلال لو اختلف')
    days = models.PositiveSmallIntegerField('عدد الأيام', default=30)
    registration_open = models.BooleanField('التسجيل مفتوح', default=True)
    prizes = models.TextField('الجوائز (بتظهر في صفحة المسابقة)', blank=True, default='',
                              help_text='سطر لكل جائزة. لو فاضي بيظهر: الجوائز هتتعلن قبل رمضان.')

    class Meta:
        verbose_name = 'مسابقة'
        verbose_name_plural = 'المسابقات'

    def __str__(self):
        return self.title

    @property
    def end_date(self):
        return self.start_date + timedelta(days=self.days - 1)

    def today_index(self, today=None):
        """رقم يوم المسابقة النهارده (1 = أول رمضان)؛ ممكن يكون سالب أو أكبر من عدد الأيام"""
        return ((today or timezone.localdate()) - self.start_date).days + 1

    def phase(self, today=None):
        d = self.today_index(today)
        return 'before' if d < 1 else 'after' if d > self.days + GRACE_DAYS else 'running'

    def open_days(self, today=None):
        """الأيام اللي ينفع تتجاوب النهارده (النهارده وامبارح)"""
        d = self.today_index(today)
        return [x for x in (d, d - GRACE_DAYS) if 1 <= x <= self.days]


class Participant(models.Model):
    AGE = [('kids', 'طفل (أقل من 13 سنة)'), ('adults', 'كبير (13 سنة فأكثر)')]
    GENDER = [('m', 'ذكر'), ('f', 'أنثى')]

    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name='participants')
    token = models.CharField(max_length=40, unique=True, default=new_token, editable=False)
    name = models.CharField('الاسم', max_length=40)
    gender = models.CharField('النوع', max_length=1, choices=GENDER, default='m')
    age_group = models.CharField('الفئة', max_length=10, choices=AGE, default='adults')
    country = models.CharField('الدولة', max_length=60, blank=True, default='')
    phone = models.CharField('واتساب (المتسابق أو ولي الأمر)', max_length=25)
    contact_ok = models.BooleanField('موافق نكلمه عن الحلقات', default=False)
    contacted = models.BooleanField('اتكلمنا معاه', default=False)
    points = models.PositiveIntegerField('النقاط', default=0)
    days_active = models.PositiveSmallIntegerField('أيام المشاركة', default=0)
    created_at = models.DateTimeField('التسجيل', auto_now_add=True)

    class Meta:
        verbose_name = 'متسابق'
        verbose_name_plural = 'المتسابقين (عملاء محتملين)'
        ordering = ['-points', 'created_at']
        indexes = [models.Index(fields=['competition', '-points'])]

    def __str__(self):
        return self.name

    def refresh_totals(self):
        agg = self.entries.aggregate(p=models.Sum('points'), n=models.Count('id'))
        self.points, self.days_active = agg['p'] or 0, agg['n'] or 0
        self.save(update_fields=['points', 'days_active'])

    def rank(self):
        return Participant.objects.filter(competition=self.competition, points__gt=self.points).count() + 1

    def streak(self, today_index):
        days = set(self.entries.values_list('day', flat=True))
        d = today_index if today_index in days else today_index - 1
        n = 0
        while d in days:
            n, d = n + 1, d - 1
        return n


class Entry(models.Model):
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, related_name='entries')
    day = models.PositiveSmallIntegerField('اليوم')
    reading = models.CharField('الورد', max_length=10, choices=READING, default='none')
    quiz_right = models.PositiveSmallIntegerField('إجابات صح', default=0)
    tasmee = models.BooleanField('سمّع', default=False)
    points = models.PositiveSmallIntegerField('النقاط', default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'مشاركة يومية'
        verbose_name_plural = 'المشاركات اليومية'
        unique_together = [('participant', 'day')]
        ordering = ['day']

    def compute_points(self):
        self.points = READING_POINTS.get(self.reading, 0) + QUIZ_POINTS * self.quiz_right + (TASMEE_POINTS if self.tasmee else 0)
        return self.points


RAMADAN_1448 = date(2027, 2, 8)
