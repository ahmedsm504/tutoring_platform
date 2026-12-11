"""لغة بوابة الطالب.

الطالب اللي سجّل من الموقع الإنجليزي أو الفرنساوي بيشوف البوابة بلغته (Student.portal_language)،
والإدارة تقدر تغيّرها من «تعديل الطالب». الترجمات في locale/en و locale/fr (ملفات .po، والـ .mo
بتتعمل بـ `python manage.py compilemessages`).

اللغة بتتفعّل بس في صفحات بوابة الطالب (/student-portal/) وطلبات الشات اللي بيبعتها الطالب (/chat/api/):
الموقع العام والمعلمات والمشرفات والإدارة بيفضلوا بالعربي زي ما هم.
"""
from django.utils import translation

PORTAL_LANGUAGES = (('ar', 'العربية'), ('en', 'English'), ('fr', 'Français'))
PREFIXES = ('/student-portal/', '/chat/api/', '/chat/file/')


def student_language(user):
    """لغة البوابة لحساب الطالب، أو '' لو الحساب مش طالب"""
    if not getattr(user, 'is_authenticated', False) or user.is_staff:
        return ''
    student = getattr(user, 'core_student', None)
    if student is None:
        return ''
    lang = getattr(student, 'portal_language', '') or 'ar'
    return lang if lang in dict(PORTAL_LANGUAGES) else 'ar'


class StudentPortalLanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        lang = ''
        if request.path.startswith(PREFIXES):
            try:
                lang = student_language(request.user)
            except Exception:  # أي مشكلة في الحساب: البوابة تفضل بالعربي
                lang = ''
        if not lang or lang == 'ar':
            return self.get_response(request)
        with translation.override(lang):
            request.LANGUAGE_CODE = lang
            response = self.get_response(request)
            response.setdefault('Content-Language', lang)
            return response
