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

# نصوص الصفحة: العربي للموقع العربي، والإنجليزي/الفرنساوي للي حجز من /en/ أو /fr/.
# البيانات اللي بتتسجل (اسم البرنامج، الملاحظة على الحجز، تنبيه الإدارة) بتفضل بالعربي للإدارة.
TEXTS = {
    'ar': {
        'title': 'كمّل تسجيلك وافتح حسابك | مؤسسة العجمي',
        'meta': 'كمّل بيانات الطالب واختار المواعيد اللي تناسبك، وحسابك في بوابة الطالب هيتفتح علطول.',
        'h1': 'كمّل تسجيلك وافتح حسابك 🎓',
        'lead': 'حجزك وصل يا {name}. كمّل البيانات دي وحسابك هيتفتح علطول.',
        'review': 'راجع الحاجات اللي عليها ملاحظة تحت.',
        'sec_student': '👦 بيانات الطالب', 'name': 'اسم الطالب', 'age': 'السن',
        'program': 'البرنامج (لو مش متأكد سيبه)', 'program_unsure': 'المعلمة تحدده بعد الحلقة التجريبية',
        'sec_times': '📅 المواعيد اللي تناسبك', 'days': 'الأيام', 'time': 'الساعة (بتوقيت بلدك)',
        'lessons': 'عدد الحلقات في الشهر', 'lessons_word': 'حلقات', 'minutes': 'مدة الحلقة', 'minutes_word': 'دقيقة',
        'notes': 'ملاحظات (اختياري)', 'notes_ph': 'مثلًا: بيحفظ جزء عم، أو محتاج معلمة صبورة',
        'sec_pw': '🔒 كلمة السر',
        'pw_help': 'هتدخل بيها إنت وولي الأمر. اسم المستخدم هيبقى رقم الواتساب اللي حجزت بيه، وهيظهرلك بعد التسجيل.',
        'pw': 'كلمة السر', 'pw2': 'اكتبها تاني', 'submit': 'افتح حسابي 🎉',
        'privacy': 'رقمك مش بيظهر للمعلمة. كل التواصل بيبقى من شات الموقع.', 'tz': 'توقيتك: ',
        'e_name': 'اكتب اسم الطالب.', 'e_age': 'اكتب سن الطالب بالأرقام.', 'e_days': 'اختار يوم واحد على الأقل.',
        'e_time': 'اختار الساعة اللي تناسبك.', 'e_lessons': 'اختار عدد الحلقات في الشهر.', 'e_minutes': 'اختار مدة الحلقة.',
        'e_pw': 'كلمة السر لازم تبقى {n} حروف أو أرقام على الأقل.', 'e_pw2': 'كلمتين السر مش زي بعض.',
        'book_first': 'احجز حلقتك المجانية الأول، وبعدها تقدر تفتح حسابك.',
        'week': dict(WEEK_DAYS),
    },
    'en': {
        'title': 'Complete your registration | Al-Agmi Quran Academy',
        'meta': 'Add the student’s details and pick the days and time that suit you. Your student account opens straight away.',
        'h1': 'Complete your registration 🎓',
        'lead': 'Your booking has arrived, {name}. Fill in these details and your account opens straight away.',
        'review': 'Please check the fields marked below.',
        'sec_student': '👦 Student details', 'name': 'Student’s name', 'age': 'Age',
        'program': 'Programme (leave it if you are not sure)', 'program_unsure': 'The teacher will choose after the trial class',
        'sec_times': '📅 Days and time that suit you', 'days': 'Days', 'time': 'Time (your local time)',
        'lessons': 'Classes per month', 'lessons_word': 'classes', 'minutes': 'Class length', 'minutes_word': 'minutes',
        'notes': 'Notes (optional)', 'notes_ph': 'For example: memorising Juz Amma, or needs a very patient teacher',
        'sec_pw': '🔒 Password',
        'pw_help': 'You and the parent will log in with it. Your username will be the WhatsApp number you booked with, and we show it to you after you sign up.',
        'pw': 'Password', 'pw2': 'Type it again', 'submit': 'Open my account 🎉',
        'privacy': 'Your number is never shown to the teacher. All contact goes through the site’s chat.', 'tz': 'Your time zone: ',
        'e_name': 'Please write the student’s name.', 'e_age': 'Please write the student’s age in numbers.',
        'e_days': 'Pick at least one day.', 'e_time': 'Pick the time that suits you.',
        'e_lessons': 'Pick how many classes per month.', 'e_minutes': 'Pick the class length.',
        'e_pw': 'The password must be at least {n} letters or numbers.', 'e_pw2': 'The two passwords do not match.',
        'book_first': 'Book your free class first, then you can open your account.',
        'week': {'sat': 'Saturday', 'sun': 'Sunday', 'mon': 'Monday', 'tue': 'Tuesday',
                 'wed': 'Wednesday', 'thu': 'Thursday', 'fri': 'Friday'},
    },
    'fr': {
        'title': 'Finalisez votre inscription | Al-Agmi Quran Academy',
        'meta': 'Ajoutez les informations de l’élève et choisissez les jours et l’heure qui vous conviennent. Votre compte s’ouvre aussitôt.',
        'h1': 'Finalisez votre inscription 🎓',
        'lead': 'Votre réservation est bien arrivée, {name}. Complétez ces informations et votre compte s’ouvre aussitôt.',
        'review': 'Merci de vérifier les champs signalés ci-dessous.',
        'sec_student': '👦 L’élève', 'name': 'Nom de l’élève', 'age': 'Âge',
        'program': 'Programme (laissez vide si vous hésitez)', 'program_unsure': 'L’enseignante le choisira après le cours d’essai',
        'sec_times': '📅 Les jours et l’heure qui vous conviennent', 'days': 'Jours', 'time': 'Heure (votre heure locale)',
        'lessons': 'Cours par mois', 'lessons_word': 'cours', 'minutes': 'Durée du cours', 'minutes_word': 'minutes',
        'notes': 'Remarques (facultatif)', 'notes_ph': 'Par exemple : mémorise le Juz Amma, ou a besoin d’une enseignante très patiente',
        'sec_pw': '🔒 Mot de passe',
        'pw_help': 'Vous et le parent vous connecterez avec. Votre identifiant sera le numéro WhatsApp utilisé pour la réservation ; il s’affiche après l’inscription.',
        'pw': 'Mot de passe', 'pw2': 'Retapez-le', 'submit': 'Ouvrir mon compte 🎉',
        'privacy': 'Votre numéro n’est jamais montré à l’enseignante. Tous les échanges passent par le chat du site.', 'tz': 'Votre fuseau horaire : ',
        'e_name': 'Indiquez le nom de l’élève.', 'e_age': 'Indiquez l’âge de l’élève en chiffres.',
        'e_days': 'Choisissez au moins un jour.', 'e_time': 'Choisissez l’heure qui vous convient.',
        'e_lessons': 'Choisissez le nombre de cours par mois.', 'e_minutes': 'Choisissez la durée du cours.',
        'e_pw': 'Le mot de passe doit contenir au moins {n} lettres ou chiffres.', 'e_pw2': 'Les deux mots de passe ne correspondent pas.',
        'book_first': 'Réservez d’abord votre cours gratuit, puis vous pourrez ouvrir votre compte.',
        'week': {'sat': 'Samedi', 'sun': 'Dimanche', 'mon': 'Lundi', 'tue': 'Mardi',
                 'wed': 'Mercredi', 'thu': 'Jeudi', 'fri': 'Vendredi'},
    },
}
CONTACT_URL = {'ar': 'contact', 'en': 'en_contact', 'fr': 'fr_contact'}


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


def _programs(lang):
    if lang == 'en':
        from .en_content import PROGRAMS
    elif lang == 'fr':
        from .fr_content import PROGRAMS
    else:
        from .site_content import PROGRAMS
    return PROGRAMS


def signup_page(request, lang='ar'):
    from .site_content import PROGRAMS as AR_PROGRAMS
    t = TEXTS[lang]
    programs = _programs(lang)
    booking = _booking_for(request)
    if not booking:
        # كل حجز بيدّي تسجيل واحد بس (لو ولي الأمر عنده طفلين يحجز تاني للتاني)
        if request.user.is_authenticated and hasattr(request.user, 'core_student'):
            return redirect('student_portal_home')
        messages.info(request, t['book_first'])
        return redirect(CONTACT_URL[lang])

    data = request.POST if request.method == 'POST' else {}
    errors = {}
    if request.method == 'POST':
        name = (data.get('student_name') or '').strip()[:255]
        age = (data.get('age') or '').strip()
        days = [d for d in data.getlist('days') if d in dict(WEEK_DAYS)]
        time_s = (data.get('time') or '').strip()
        lessons = int(data.get('lessons')) if (data.get('lessons') or '').isdigit() else 0
        minutes = int(data.get('minutes')) if (data.get('minutes') or '').isdigit() else 0
        # اسم البرنامج بيتسجل بالعربي للإدارة مهما كانت لغة الصفحة
        program = next((p for p in AR_PROGRAMS if p['slug'] == data.get('program')), None)
        password, password2 = data.get('password') or '', data.get('password2') or ''
        try:
            pref_time = datetime.strptime(time_s, '%H:%M').time()
        except ValueError:
            pref_time = None

        if len(name) < 2:
            errors['student_name'] = t['e_name']
        if not age.isdigit() or not 3 <= int(age) <= 90:
            errors['age'] = t['e_age']
        if not days:
            errors['days'] = t['e_days']
        if not pref_time:
            errors['time'] = t['e_time']
        if lessons not in LESSONS_CHOICES:
            errors['lessons'] = t['e_lessons']
        if minutes not in MINUTES_CHOICES:
            errors['minutes'] = t['e_minutes']
        if len(password) < MIN_PASSWORD:
            errors['password'] = t['e_pw'].format(n=MIN_PASSWORD)
        elif password != password2:
            errors['password2'] = t['e_pw2']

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
                site = {'en': ' من الموقع الإنجليزي', 'fr': ' من الموقع الفرنساوي'}.get(lang, '')
                booking.notes = ((booking.notes or '').strip() + f'\n✅ كمّل تسجيله وفتح حساب على الموقع{site} (طالب رقم {student.pk})').strip()
                booking.save(update_fields=['notes'])
            auth_login(request, user)  # بيبدّل الـsession، فالحجز اتصرف وماينفعش يتسجل عليه تاني
            request.session.pop(SESSION_KEY, None)
            request.session['signup_username'] = user.username
            try:
                from .admin_alerts import alert
                alert('🎓 طالب جديد فتح حساب', f'{name} ({country.name}) كمّل تسجيله{site}، اختاروا له معلمة.',
                      url=reverse('student_detail', args=[student.pk]))
            except Exception:  # الإشعار مايوقفش التسجيل
                pass
            return redirect('student_portal_home')

    return render(request, 'core/student_signup.html', {
        'booking': booking, 'data': data, 'errors': errors, 't': t, 'lead': t['lead'].format(name=booking.name),
        'week_days': [(k, t['week'][k]) for k, _ in WEEK_DAYS],
        'programs': programs, 'lessons_choices': LESSONS_CHOICES, 'minutes_choices': MINUTES_CHOICES,
        'chosen_days': data.getlist('days') if data else [],
    })


def signup_page_en(request):
    return signup_page(request, 'en')


def signup_page_fr(request):
    return signup_page(request, 'fr')
