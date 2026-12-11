"""صفحة دخول واحدة للكل (طالب/ولي أمر، معلمة، مشرفة، إدارة).

اختيار الدور فوق بيغير الكلام بس، لكن التوجيه بعد الدخول بيتحدد من الحساب
نفسه (accounts.views._home_for)، فلو حد اختار "معلمة" وحسابه حساب طالب
بيدخل بوابة الطالب عادي. وفيه حد لمحاولات كلمة السر الغلط عشان محدش يجرب
كلمات سر كتير على حساب حد."""
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.core.cache import cache
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import translation
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext

from .geo import client_ip

ROLES = [
    ('student', '🎓', 'طالب / ولي أمر', 'بتشوف مواعيد حلقاتك وتقاريرك وتكلم معلمتك. ولي الأمر بيدخل بنفس حساب الطالب.'),
    ('teacher', '👩‍🏫', 'معلمة', 'جدول حلقاتك وطلابك والشات. الحساب بتعمله الإدارة.'),
    ('supervisor', '🧑‍💼', 'مشرفة', 'معلماتك وحلقاتهم والتأخيرات والشات. الحساب بتعمله الإدارة.'),
]
ROLE_KEYS = {r[0] for r in ROLES}
MAX_FAILS = 8          # محاولات غلط لنفس الاسم من نفس الجهاز
MAX_FAILS_IP = 30      # محاولات غلط من نفس الجهاز لأي أسماء
WINDOW = 15 * 60


def _keys(request, username):
    ip = client_ip(request) or 'x'
    return f'login-fail:{ip}:{username.lower()[:60]}', f'login-fail-ip:{ip}'


def _blocked(request, username):
    k_user, k_ip = _keys(request, username)
    return cache.get(k_user, 0) >= MAX_FAILS or cache.get(k_ip, 0) >= MAX_FAILS_IP


def _note_fail(request, username):
    for k in _keys(request, username):
        if not cache.add(k, 1, WINDOW):
            try:
                cache.incr(k)
            except ValueError:
                cache.set(k, 1, WINDOW)


def _clear_fails(request, username):
    cache.delete(_keys(request, username)[0])


def home_url_for(user):
    from accounts.views import _home_for
    return reverse(_home_for(user))


def _safe_next(request):
    nxt = request.POST.get('next') or request.GET.get('next') or ''
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return nxt
    return ''


# صفحة الدخول بالإنجليزي والفرنساوي (/en/login/ و /fr/login/): للطلاب اللي سجّلوا من الموقع الإنجليزي/الفرنساوي.
# الكلام بيتترجم من locale/، والمعلمات والمشرفات بيدخلوا من الصفحة العربي.
LOGIN_URLS = {'ar': ('home', 'contact'), 'en': ('en_home', 'en_contact'), 'fr': ('fr_home', 'fr_contact')}


def portal_login_en(request):
    return portal_login(request, lang='en')


def portal_login_fr(request):
    return portal_login(request, lang='fr')


def portal_login(request, lang='ar'):
    if lang != 'ar':
        with translation.override(lang):
            return _portal_login(request, lang)
    return _portal_login(request, lang)


def _portal_login(request, lang):
    role = request.POST.get('as') or request.GET.get('as') or 'student'
    if role not in ROLE_KEYS or lang != 'ar':
        role = 'student'
    if request.user.is_authenticated:
        return redirect(_safe_next(request) or home_url_for(request.user))

    username = ''
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        if _blocked(request, username):
            messages.error(request, gettext('محاولات غلط كتير. استنى ربع ساعة وجرّب تاني، أو كلم الإدارة.'))
        else:
            user = authenticate(request, username=username, password=password)
            if user is None:
                _note_fail(request, username)
                messages.error(request, gettext('اسم المستخدم أو كلمة السر غلط.'))
            elif not user.is_active:
                messages.error(request, gettext('الحساب ده متوقف، كلم الإدارة.'))
            else:
                _clear_fails(request, username)
                auth_login(request, user)
                return redirect(_safe_next(request) or home_url_for(user))

    home, contact = LOGIN_URLS[lang]
    return render(request, 'core/login.html', {
        'roles': ROLES if lang == 'ar' else [], 'role': role, 'username': username, 'next': _safe_next(request),
        'home_url': reverse(home), 'contact_url': reverse(contact), 'lang': lang,
    }, status=200)


def login_redirect(role):
    """صفحات الدخول القديمة (لكل بوابة لوحدها) بقت بتحوّل على الصفحة الموحدة."""
    def view(request):
        url = reverse('portal_login') + f'?as={role}'
        nxt = _safe_next(request)
        if nxt:
            from urllib.parse import quote
            url += '&next=' + quote(nxt)
        return redirect(url)
    return view
