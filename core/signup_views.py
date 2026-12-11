"""تسجيل الطالب بعد الحجز: الحجز القصير (الاسم + الواتساب) بيفضل زي ما هو عشان
الحجوزات متقلش، وبعده علطول الزائر يقدر يكمّل بياناته ويختار مواعيده ويعمل
كلمة سر، وحسابه في بوابة الطالب بيتفتح في ساعتها.

التسجيل مربوط بالحجز اللي اتعمل من نفس المتصفح (رقمه في الـ session)، فمحدش
يقدر يفتح حساب على حجز حد تاني، وكل مرة الفورم تتبعت بتدّي تسجيل واحد بس. الطالب بيبدأ بحالة «جديد» لحد ما الإدارة
تختار له معلمة."""
import re
from datetime import datetime
from zoneinfo import available_timezones

from django.contrib import messages
from django.contrib.auth import get_user_model, login as auth_login
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from .models import WEEK_DAYS, Country, Student

SESSION_KEY = 'signup_booking'
MIN_PASSWORD = 6
LESSONS_CHOICES = (4, 8, 12)
MINUTES_CHOICES = (40, 60)
_ZONES = None


def remember_booking(request, booking):
    request.session[SESSION_KEY] = booking.pk


def _valid_zone(name):
    global _ZONES
    if _ZONES is None:
        _ZONES = available_timezones()
    return name if name in _ZONES else ''


def _booking_for(request):
    from accounts.models import TrialBooking
    pk = request.session.get(SESSION_KEY)
    if not pk:
        return None
    return TrialBooking.objects.filter(pk=pk).first()


def _username_for(phone):
    User = get_user_model()
    base = re.sub(r'\D', '', phone or '')[-15:] or 'student'
    name, n = base, 1
    while User.objects.filter(username=name).exists():
        n += 1
        name = f'{base}-{n}'
    return name


def _month_label(now):
    from .views import ARABIC_MONTHS
    return f'{ARABIC_MONTHS.get(now.month, now.month)} {now.year}'


def signup_page(request):
    from .site_content import PROGRAMS
    booking = _booking_for(request)
    if not booking:
        # كل حجز بيدّي تسجيل واحد بس (لو ولي الأمر عنده طفلين يحجز تاني للتاني)
        if request.user.is_authenticated and hasattr(request.user, 'core_student'):
            return redirect('student_portal_home')
        messages.info(request, 'احجز حلقتك المجانية الأول، وبعدها تقدر تفتح حسابك.')
        return redirect('contact')

    data = request.POST if request.method == 'POST' else {}
    errors = {}
    if request.method == 'POST':
        name = (data.get('student_name') or '').strip()[:255]
        age = (data.get('age') or '').strip()
        days = [d for d in data.getlist('days') if d in dict(WEEK_DAYS)]
        time_s = (data.get('time') or '').strip()
        lessons = int(data.get('lessons')) if (data.get('lessons') or '').isdigit() else 0
        minutes = int(data.get('minutes')) if (data.get('minutes') or '').isdigit() else 0
        program = next((p for p in PROGRAMS if p['slug'] == data.get('program')), None)
        password, password2 = data.get('password') or '', data.get('password2') or ''
        try:
            pref_time = datetime.strptime(time_s, '%H:%M').time()
        except ValueError:
            pref_time = None

        if len(name) < 2:
            errors['student_name'] = 'اكتب اسم الطالب.'
        if not age.isdigit() or not 3 <= int(age) <= 90:
            errors['age'] = 'اكتب سن الطالب بالأرقام.'
        if not days:
            errors['days'] = 'اختار يوم واحد على الأقل.'
        if not pref_time:
            errors['time'] = 'اختار الساعة اللي تناسبك.'
        if lessons not in LESSONS_CHOICES:
            errors['lessons'] = 'اختار عدد الحلقات في الشهر.'
        if minutes not in MINUTES_CHOICES:
            errors['minutes'] = 'اختار مدة الحلقة.'
        if len(password) < MIN_PASSWORD:
            errors['password'] = f'كلمة السر لازم تبقى {MIN_PASSWORD} حروف أو أرقام على الأقل.'
        elif password != password2:
            errors['password2'] = 'كلمتين السر مش زي بعض.'

        if not errors:
            now = timezone.now()
            notes = (data.get('notes') or '').strip()[:500]
            with transaction.atomic():
                User = get_user_model()
                user = User(username=_username_for(booking.phone), is_staff=False, is_superuser=False)
                if hasattr(user, 'user_type'):
                    user.user_type = 'student'
                user.first_name = name[:150]
                user._skip_student_profile = True
                user.set_password(password)
                user.save()
                country, _ = Country.objects.get_or_create(name=(booking.country or 'غير محدد')[:100])
                student = Student.objects.create(
                    country=country, name=name, age=int(age), guardian_phone=booking.phone[:20],
                    user=user, package_name=program['name'][:100] if program else None,
                    lessons_count=lessons, subscription_fee=0, month=_month_label(now),
                    status='new', enrollment_type='new', acquisition_source='website',
                    preferred_days=','.join(days), preferred_time=pref_time,
                    time_zone=_valid_zone((data.get('tz') or '').strip()), lesson_minutes=minutes,
                    trial_booking_id=booking.pk, notes=notes or None,
                )
                booking.notes = ((booking.notes or '').strip() + f'\n✅ كمّل تسجيله وفتح حساب على الموقع (طالب رقم {student.pk})').strip()
                booking.save(update_fields=['notes'])
            auth_login(request, user)  # بيبدّل الـsession، فالحجز اتصرف وماينفعش يتسجل عليه تاني
            request.session.pop(SESSION_KEY, None)
            request.session['signup_username'] = user.username
            try:
                from .admin_alerts import alert
                alert('🎓 طالب جديد فتح حساب', f'{name} ({country.name}) كمّل تسجيله، اختاروا له معلمة.',
                      url=reverse('student_detail', args=[student.pk]))
            except Exception:  # الإشعار مايوقفش التسجيل
                pass
            return redirect('student_portal_home')

    return render(request, 'core/student_signup.html', {
        'booking': booking, 'data': data, 'errors': errors, 'week_days': WEEK_DAYS,
        'programs': PROGRAMS, 'lessons_choices': LESSONS_CHOICES, 'minutes_choices': MINUTES_CHOICES,
        'chosen_days': data.getlist('days') if data else [],
    })
