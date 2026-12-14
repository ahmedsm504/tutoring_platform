# accounts/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import StudentProfile, Message, Session, TrialBooking
from .forms import TrialBookingForm, normalize_phone

User = get_user_model()


# ==========================================
# تسجيل مستخدم جديد
# ==========================================
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        full_name = request.POST.get('full_name', '').strip()
        country = request.POST.get('country', '').strip()
        phone = request.POST.get('phone', '').strip()
        parent_phone = request.POST.get('parent_phone', '').strip()
        age = request.POST.get('age', '').strip()
        lessons_count = request.POST.get('lessons_count')
        session_duration = request.POST.get('session_duration')
        package_name = request.POST.get('package_name', '').strip()

        # التحقق من الحقول
        if not all([username, email, password, full_name, country, phone,
                    parent_phone, age, lessons_count, session_duration, package_name]):
            messages.error(request, "الرجاء ملء جميع الحقول المطلوبة.")
            return redirect('register')

        # التحقق من القيم الرقمية
        try:
            age = int(age)
            lessons_count = int(lessons_count)
            session_duration = int(session_duration)
        except ValueError:
            messages.error(request, "يجب إدخال قيم رقمية صحيحة.")
            return redirect('register')

        # التحقق من اسم المستخدم
        if User.objects.filter(username=username).exists():
            messages.error(request, "اسم المستخدم مستخدم بالفعل.")
            return redirect('register')

        # إنشاء المستخدم
        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                user_type='student'
            )

            # إنشاء/تحديث البروفايل
            profile, created = StudentProfile.objects.get_or_create(user=user)
            profile.full_name = full_name
            profile.country = country
            profile.phone = phone
            profile.parent_phone = parent_phone
            profile.age = age
            profile.lessons_count = lessons_count
            profile.session_duration = session_duration
            profile.package_name = package_name
            profile.save()

            messages.success(request, "تم التسجيل بنجاح! يمكنك الآن تسجيل الدخول.")
            return redirect('login')
        
        except Exception:
            messages.error(request, "حدث خطأ أثناء التسجيل، حاول مرة أخرى.")
            return redirect('register')

    return render(request, 'accounts/register.html')


# ==========================================
# تسجيل الدخول
# ==========================================
def _home_for(user):
    """كل نوع حساب يروح على لوحته الصح (المعلمة/المشرفة/الطالب/الإدارة ليهم بورتالات منفصلة)"""
    if hasattr(user, 'core_student'):
        return 'student_portal_home'
    if hasattr(user, 'teacher_profile'):
        return 'teacher_portal_home'
    if hasattr(user, 'supervisor_profile'):
        return 'supervisor_portal_home'
    if user.is_staff:
        return 'dashboard_home'
    if user.user_type == 'student':
        return 'student_dashboard'
    if user.user_type in ['supervisor', 'admin']:
        return 'supervisor_dashboard'
    return 'home'


def login_view(request):
    if request.user.is_authenticated:
        return redirect(_home_for(request.user))
    if request.method != 'POST':
        from core.login_views import login_redirect
        return login_redirect('student')(request)

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'مرحباً {user.username}! تم تسجيل الدخول بنجاح.')
            return redirect(_home_for(user))
        else:
            messages.error(request, 'اسم المستخدم أو كلمة المرور غير صحيحة.')

    return render(request, 'accounts/login.html')


# ==========================================
# تسجيل الخروج
# ==========================================
@login_required
def logout_view(request):
    username = request.user.username
    logout(request)
    messages.info(request, f'وداعاً {username}! تم تسجيل الخروج بنجاح.')
    return redirect('home')


from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def thank_you(request):
    return render(request, 'accounts/thank_you.html')

# ==========================================
# صفحة التواصل وحجز التجربة
# ==========================================
def _partial_booking(token):
    """الحجز اللي اتسجل من الخطوة الأولى (لو التوكن سليم ولسه مش مكتمل)"""
    from django.core import signing
    if not token:
        return None
    try:
        pk = signing.loads(token, salt='trial-booking', max_age=2 * 86400)
    except signing.BadSignature:
        return None
    return TrialBooking.objects.filter(pk=pk, is_complete=False).first()


def _recent_partial(phone):
    """حجز خطوة أولى بنفس الرقم في آخر يومين (لو التوكن ملحقش يوصل)"""
    from datetime import timedelta
    from django.utils import timezone
    if not phone:
        return None
    return (TrialBooking.objects.filter(phone=phone.strip(), is_complete=False,
                                        created_at__gte=timezone.now() - timedelta(days=2))
            .order_by('-created_at').first())


def _digits(phone):
    import re
    return re.sub(r'\D', '', phone or '')[-9:]


def _recent_complete(phone, hours=24):
    """حجز مكتمل بنفس الرقم في آخر 24 ساعة: الزائر بعت الفورم تاني، فنحدّث حجزه بدل حجز مكرر"""
    from datetime import timedelta
    from django.utils import timezone
    d = _digits(phone)
    if len(d) < 7:
        return None
    recent = TrialBooking.objects.filter(is_complete=True, created_at__gte=timezone.now() - timedelta(hours=hours))
    return next((b for b in recent.order_by('-created_at') if _digits(b.phone) == d), None)


def set_price_quote(booking, request, keep=None):
    """بنسجل مع الحجز السعر المناسب لبلد الزائر وقتها (حصة 40 دقيقة بعملته)، عشان المشرف يقول نفس الرقم
    حتى لو الأسعار اتغيرت بعدين. حجز الخطوة الأولى بيحتفظ بسعره."""
    if keep is not None and keep.price_quote:
        booking.price_currency, booking.price_quote = keep.price_currency, keep.price_quote
        return
    from core import geo
    from core.pricing import quote, CURRENCIES, DEFAULT_EN
    code = geo.visitor_currency(request)
    code = code if code in CURRENCIES else DEFAULT_EN
    booking.price_currency, booking.price_quote = code, quote(code)


def save_booking(request, form, en=False):
    """يحفظ الحجز الكامل: يكمّل حجز الخطوة الأولى لو موجود، ويسجل المصدر.
    لو نفس الرقم حجز في آخر 24 ساعة بيتحدث حجزه القديم بدل حجز جديد، ومن غير تنبيه تاني للإدارة."""
    from . import tracking
    phone = form.cleaned_data.get('phone')
    partial = _partial_booking(request.POST.get('booking_token')) or _recent_partial(phone)
    previous = None if partial else _recent_complete(phone)
    booking = form.save(commit=False)
    if partial or previous:
        old = partial or previous
        booking.pk, booking.created_at, booking.is_contacted = old.pk, old.created_at, old.is_contacted
    if previous:  # بعت الفورم تاني: نفس الحجز، ونضيف أي ملاحظة جديدة
        old_notes, new_notes = (previous.notes or '').strip(), (booking.notes or '').strip()
        booking.notes = old_notes if new_notes in old_notes else '\n'.join(x for x in (old_notes, new_notes) if x)
        booking.is_complete = booking.alert_sent = True
        for f in ('source', 'from_page', 'landing_page', 'referrer', 'campaign', 'cta', 'program', 'price_currency', 'price_quote'):
            setattr(booking, f, getattr(previous, f))  # المصدر الأصلي للحجز الأول
        booking.save()
        _remember_for_signup(request, booking)
        return booking
    booking.is_complete = True
    if en:
        booking.notes = ('[EN site] ' + (booking.notes or '').strip()).strip()
    tracking.apply(booking, request.POST, request.GET)
    set_price_quote(booking, request, keep=partial)
    booking.alert_sent = True  # اكتمل، فمفيش تنبيه «مكملش»
    booking.save()
    from .booking_alerts import notify_new
    notify_new(booking)
    _remember_for_signup(request, booking)
    return booking


def _remember_for_signup(request, booking):
    """بعد الحجز الزائر يقدر يكمّل تسجيله ويفتح حسابه (core.signup_views)"""
    from core.signup_views import remember_booking
    remember_booking(request, booking)


def contact_view(request):
    if request.method == "POST":
        form = TrialBookingForm(request.POST)
        if form.is_valid():
            save_booking(request, form)
            return redirect('thank_you')
        else:
            messages.error(request, "حدث خطأ في الحجز. الرجاء المحاولة مرة أخرى.")
    else:
        initial = {}
        if request.GET.get('ref') == 'country-saudi-arabia':
            initial['country'] = 'السعودية'
        slug = request.GET.get('program', '')
        from core.site_content import PROGRAMS
        prog = next((p for p in PROGRAMS if p['slug'] == slug), None)
        if prog:
            initial['notes'] = f"مهتم بـ{prog['kind']} {prog['name']}"
        elif slug.strip():
            # روابط قديمة بتبعت اسم البرنامج نص عادي (مثلًا «تعليم التجويد»): نحطه في الملاحظات بدل ما يضيع
            initial['notes'] = f"مهتم بـ{slug.strip()[:60]}"
        note = (request.GET.get('note') or '').strip()[:300]
        if note:
            initial['notes'] = (initial.get('notes', '') + '\n' + note).strip()
        form = TrialBookingForm(initial=initial)

    return render(request, 'accounts/contact.html', {'form': form})


@require_POST
def booking_start(request):
    """الخطوة الأولى من فورم الحجز (الاسم + رقم الواتساب): بتتسجل فورًا كحجز «مش مكتمل»
    عشان لو الزائر مكملش، الإدارة تقدر تكلمه برضه."""
    import re
    from django.core import signing
    from django.http import JsonResponse
    from . import tracking
    name = (request.POST.get('name') or '').strip()[:100]
    phone = normalize_phone((request.POST.get('phone') or '').strip()[:20])
    if not name or len(re.sub(r'\D', '', phone)) < 7 or request.POST.get('website'):
        return JsonResponse({'ok': False}, status=400)
    partial = _partial_booking(request.POST.get('booking_token')) or _recent_partial(phone)
    if not partial and _recent_complete(phone):
        return JsonResponse({'ok': True, 'token': ''})  # حجز بالفعل النهارده: متعملش حجز ناقص جديد
    booking = partial or TrialBooking(is_complete=False)
    booking.name, booking.phone = name, phone
    set_price_quote(booking, request, keep=partial)
    if request.POST.get('lang') == 'en' and not booking.notes:
        booking.notes = '[EN site]'
    tracking.apply(booking, request.POST)
    booking.save()
    return JsonResponse({'ok': True, 'token': signing.dumps(booking.pk, salt='trial-booking')})


# ==========================================
# لوحة تحكم الطالب
# ==========================================
@login_required
def student_dashboard(request):
    # التحقق من أن المستخدم طالب
    if request.user.user_type != 'student':
        messages.error(request, 'غير مصرح لك بالوصول إلى هذه الصفحة')
        return redirect('home')

    try:
        profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        messages.error(request, 'الملف الشخصي غير موجود. الرجاء التسجيل أولاً.')
        return redirect('register')

    # جلب الجلسات
    sessions = profile.sessions.all().order_by('-date')
    
    # جلب الرسائل بين الطالب والمشرف
    if profile.supervisor:
        messages_list = Message.objects.filter(
            Q(sender=request.user, recipient=profile.supervisor) |
            Q(sender=profile.supervisor, recipient=request.user)
        ).order_by('created_at')
    else:
        messages_list = []

    context = {
        'profile': profile,
        'sessions': sessions,
        'messages': messages_list,
    }

    return render(request, 'accounts/dashboard.html', context)


# ==========================================
# إرسال رسالة (للطالب)
# ==========================================
@login_required
def send_message(request):
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        
        if not content:
            messages.error(request, 'الرسالة فارغة!')
            return redirect('student_dashboard')

        try:
            # جلب بروفايل الطالب
            profile = StudentProfile.objects.get(user=request.user)
            
            # التحقق من وجود مشرف
            if not profile.supervisor:
                messages.error(request, 'لم يتم تعيين مشرف لك بعد.')
                return redirect('student_dashboard')

            # إنشاء الرسالة
            Message.objects.create(
                sender=request.user,
                recipient=profile.supervisor,
                content=content,
                is_read=False
            )
            
            messages.success(request, 'تم إرسال الرسالة بنجاح ✅')
        
        except StudentProfile.DoesNotExist:
            messages.error(request, 'الملف الشخصي غير موجود.')
        except Exception as e:
            messages.error(request, f'حدث خطأ: {str(e)}')

    return redirect('student_dashboard')


# ==========================================
# صفحة الملف الشخصي
# ==========================================
@login_required
def profile_view(request):
    try:
        profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        messages.error(request, 'الملف الشخصي غير موجود. الرجاء التسجيل أولاً.')
        return redirect('register')

    # جلب الجلسات
    sessions = profile.sessions.all().order_by('-date')

    context = {
        'profile': profile,
        'sessions': sessions,
    }

    return render(request, 'accounts/profile.html', context)


# ==========================================
# لوحة تحكم المشرف
# ==========================================
@login_required
def supervisor_dashboard(request):
    # التحقق من صلاحيات المشرف
    if request.user.user_type not in ['supervisor', 'admin']:
        messages.error(request, 'غير مصرح لك بالوصول إلى هذه الصفحة')
        return redirect('home')
    
    # جلب الطلاب
    students = StudentProfile.objects.filter(
        supervisor=request.user
    ).select_related('user').prefetch_related('sessions')
    
    # معالجة POST requests
    if request.method == 'POST':
        # إضافة جلسة
        if 'add_session' in request.POST:
            student_id = request.POST.get('student_id')
            date = request.POST.get('date')
            
            try:
                student = students.get(user__id=student_id)
                Session.objects.create(
                    student=student,
                    date=date,
                    status=''
                )
                messages.success(request, f'✅ تم إضافة الجلسة بنجاح للطالب {student.full_name}')
            except StudentProfile.DoesNotExist:
                messages.error(request, '❌ الطالب غير موجود')
            except Exception as e:
                messages.error(request, f'❌ خطأ: {str(e)}')
        
        # تحديث حالة جلسة
        elif 'update_status' in request.POST:
            session_id = request.POST.get('session_id')
            status = request.POST.get('status')
            
            try:
                if status not in ('present', 'absent', ''):
                    raise Session.DoesNotExist
                session = Session.objects.get(id=session_id, student__in=students)
                session.status = status
                session.save()
                
                status_text = {'present': 'حاضر ✓', 'absent': 'غائب ✗'}.get(status, 'غير محدد')
                messages.success(request, f'✅ تم تحديث الحالة إلى: {status_text}')
            except Session.DoesNotExist:
                messages.error(request, '❌ الجلسة غير موجودة')
            except Exception as e:
                messages.error(request, f'❌ خطأ: {str(e)}')
        
        # حذف جلسة
        elif 'delete_session' in request.POST:
            session_id = request.POST.get('session_id')
            
            try:
                session = Session.objects.get(id=session_id, student__in=students)
                student_name = session.student.full_name
                session.delete()
                messages.success(request, f'✅ تم حذف جلسة {student_name}')
            except Session.DoesNotExist:
                messages.error(request, '❌ الجلسة غير موجودة')
            except Exception as e:
                messages.error(request, f'❌ خطأ: {str(e)}')
        
        # إرسال رسالة
        elif 'send_message' in request.POST:
            student_id = request.POST.get('student_id')
            content = request.POST.get('content', '').strip()
            
            if not content:
                messages.error(request, '❌ الرسالة فارغة!')
            else:
                try:
                    student_user = User.objects.get(id=student_id, student_profile__in=students)
                    Message.objects.create(
                        sender=request.user,
                        recipient=student_user,
                        content=content,
                        is_read=False
                    )
                    messages.success(request, '✅ تم إرسال الرسالة')
                except User.DoesNotExist:
                    messages.error(request, '❌ الطالب غير موجود')
                except Exception as e:
                    messages.error(request, f'❌ خطأ: {str(e)}')
        
        # تحديد رسائل كمقروءة
        elif 'mark_as_read' in request.POST:
            student_id = request.POST.get('student_id')
            
            try:
                updated_count = Message.objects.filter(
                    sender_id=student_id,
                    recipient=request.user,
                    is_read=False
                ).update(is_read=True)
                
                if updated_count > 0:
                    messages.success(request, f'✅ تم تحديد {updated_count} رسالة كمقروءة')
                else:
                    messages.info(request, 'ℹ️ لا توجد رسائل جديدة')
            except Exception as e:
                messages.error(request, f'❌ خطأ: {str(e)}')
        
        return redirect('supervisor_dashboard')
    
    # حساب إجمالي الرسائل غير المقروءة
    total_unread = Message.objects.filter(
        recipient=request.user,
        is_read=False
    ).count()
    
    # إعداد بيانات الطلاب
    students_data = []
    for student in students:
        # عدد الرسائل غير المقروءة
        student.unread_messages_count = Message.objects.filter(
            sender=student.user,
            recipient=request.user,
            is_read=False
        ).count()
        
        # جميع الرسائل
        student.all_messages = Message.objects.filter(
            Q(sender=request.user, recipient=student.user) |
            Q(sender=student.user, recipient=request.user)
        ).order_by('created_at')
        
        students_data.append(student)
    
    # ترتيب: الطلاب بأحدث رسائل أولاً
    students_data.sort(key=lambda x: x.unread_messages_count, reverse=True)
    
    context = {
        'students': students_data,
        'total_unread': total_unread,
    }
    
    return render(request, 'accounts/supervisor_dashboard.html', context)


# ==========================================
# تحديد رسالة واحدة كمقروءة
# ==========================================
@login_required
def mark_message_as_read(request, message_id):
    """تحديد رسالة معينة كمقروءة"""
    try:
        message = Message.objects.get(id=message_id, recipient=request.user)
        message.is_read = True
        message.save()
        messages.success(request, 'تم تحديد الرسالة كمقروءة')
    except Message.DoesNotExist:
        messages.error(request, 'الرسالة غير موجودة')
    except Exception as e:
        messages.error(request, f'خطأ: {str(e)}')
    
    return redirect('supervisor_dashboard')


# ==========================================
# تحديد كل رسائل طالب كمقروءة
# ==========================================
@login_required
def mark_student_messages_read(request, student_id):
    """تحديد كل رسائل طالب معين كمقروءة"""
    try:
        updated_count = Message.objects.filter(
            sender_id=student_id,
            recipient=request.user,
            is_read=False
        ).update(is_read=True)
        
        if updated_count > 0:
            messages.success(request, f'تم تحديد {updated_count} رسالة كمقروءة')
        else:
            messages.info(request, 'لا توجد رسائل جديدة')
    except Exception as e:
        messages.error(request, f'خطأ: {str(e)}')
    
    return redirect('supervisor_dashboard')


# ==========================================
# API: عدد الرسائل غير المقروءة (JSON)
# ==========================================
@login_required
def get_unread_count(request):
    """
    API endpoint لجلب عدد الرسائل غير المقروءة
    يمكن استخدامه مع AJAX للتحديث التلقائي
    """
    unread_count = Message.objects.filter(
        recipient=request.user,
        is_read=False
    ).count()
    
    return JsonResponse({
        'unread_count': unread_count,
        'success': True
    })


from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import FCMToken
import json

@csrf_exempt
def save_fcm_token(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            if data.get('client_error'):
                # خطأ من متصفح الزائر أثناء الاشتراك في الإشعارات (بيظهر في صفحة حالة الإشعارات)
                from accounts.notifications import _log
                who = request.user.username if request.user.is_authenticated else 'زائر'
                _log('client', title=f"{who} • {str(data.get('page', ''))[:80]}",
                     error=f"{str(data['client_error'])[:400]}\n{request.META.get('HTTP_USER_AGENT', '')[:200]}")
                return JsonResponse({'status': 'logged'})
            token = data.get('token')
            # الطلب مش محتاج CSRF (الصفحات العامة بتتخزن في الكاش من غير توكن)، فمانربطش التوكن بالحساب
            # (إشعارات الشات وتذكير الحلقات) غير لو الطلب جاي من نفس الموقع
            from urllib.parse import urlparse
            origin = request.META.get('HTTP_ORIGIN') or request.META.get('HTTP_REFERER') or ''
            same_site = (request.META.get('HTTP_SEC_FETCH_SITE', 'same-origin') in ('same-origin', 'none')
                         and (not origin or urlparse(origin).netloc == request.get_host()))
            user = request.user if request.user.is_authenticated and same_site else None
            is_admin = bool(user and user.is_staff)

            if token and len(token) < 4096:
                FCMToken.objects.update_or_create(
                    token=token,
                    defaults={'is_admin': is_admin, 'user': user}
                )
                return JsonResponse({'status': 'success'})
            return JsonResponse({'status': 'error', 'message': 'لا يوجد token'})
        except Exception:
            return JsonResponse({'status': 'error'})
    return JsonResponse({'status': 'error'})