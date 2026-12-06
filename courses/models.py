import secrets

from django.db import models

ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'


def new_code():
    return ''.join(secrets.choice(ALPHABET) for _ in range(8))


class CourseCertificate(models.Model):
    """شهادة إتمام كورس مجاني. الاسم ورقم الواتساب بيتسجلوا هنا، فكل واحد خلّص الكورس عميل محتمل
    للإدارة (contact_ok = وافق إننا نكلمه عن الحلقات)."""
    COURSES = [('tajweed', 'كورس التجويد في 30 يوم'), ('makharij', 'كورس مخارج الحروف وصفاتها'),
               ('noor', 'كورس نور البيان للمبتدئين'), ('juzamma', 'كورس حفظ جزء عم في 30 يوم'), ('tabarak', 'كورس حفظ جزء تبارك في 30 يوم'),
               ('qadsami', 'كورس حفظ جزء قد سمع في 30 يوم'), ('salah', 'كورس تعليم الصلاة للأطفال'),
               ('seerah', 'كورس السيرة النبوية للأطفال'), ('arkan', 'كورس أركان الإسلام والإيمان للأطفال'), ('alphabet', 'Arabic Alphabet for Quran course'),
               ('waqf', 'كورس الوقف والابتداء')]
    GENDERS = [('m', 'طالب'), ('f', 'طالبة')]
    LANGS = [('ar', 'عربي'), ('en', 'إنجليزي')]

    course = models.CharField('الكورس', max_length=30, choices=COURSES, default='tajweed')
    lang = models.CharField('لغة الكورس', max_length=2, choices=LANGS, default='ar')
    code = models.CharField('رقم الشهادة', max_length=12, unique=True, default=new_code, editable=False)
    name = models.CharField('الاسم على الشهادة', max_length=60)
    gender = models.CharField('طالب/طالبة', max_length=1, choices=GENDERS, default='m')
    phone = models.CharField('واتساب', max_length=25)
    country = models.CharField('الدولة', max_length=60, blank=True, default='')
    email = models.EmailField('الإيميل', blank=True, default='')
    score = models.PositiveSmallIntegerField('نتيجة الاختبار النهائي %')
    contact_ok = models.BooleanField('موافق نكلمه عن الحلقات', default=False)
    contacted = models.BooleanField('اتكلمنا معاه', default=False)
    notes = models.TextField('ملاحظات الإدارة', blank=True, default='')
    created_at = models.DateTimeField('التاريخ', auto_now_add=True)

    class Meta:
        verbose_name = 'شهادة كورس'
        verbose_name_plural = 'شهادات الكورسات (عملاء محتملين)'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.get_course_display()})'

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('en_course_certificate' if self.lang == 'en' else 'course_certificate', args=[self.code])
