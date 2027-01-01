"""كورس التجويد المجاني: صفحة الكورس (بتتفهرس)، 30 درس (noindex عشان متنافسش المقالات)،
اختبار نهائي بيتصحح على السيرفر، وشهادة بالاسم ورقم الواتساب (عميل محتمل للإدارة).
نفس الـ views بتخدم النسخة الإنجليزي تحت /en/tajweed-course/ (lang='en' من core/urls_en.py)."""
import logging
import re

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from . import tajweed
from .models import CourseCertificate

SESSION_KEY = 'tajweed_course_passed'
log = logging.getLogger(__name__)
ERRORS = {
    'ar': {'name': 'اكتب الاسم كما تريده على الشهادة.', 'phone': 'اكتب رقم واتساب صحيح بكود الدولة.',
           'email': 'الإيميل مش صحيح، أو سيبه فاضي.'},
    'en': {'name': 'Write your name as you want it on the certificate.',
           'phone': 'Enter a valid WhatsApp number with the country code.',
           'email': 'This email address is not valid. Correct it or leave it empty.'},
}


def _lang(lang):
    if lang not in tajweed.LANGS:
        raise Http404
    return lang


def _tpl(name, lang):
    return f'courses/{name}.html' if lang == 'ar' else f'{lang}/courses/{name}.html'


def _url_name(name, lang):
    return name if lang == 'ar' else f'{lang}_{name}'


def _session_key(lang):
    return SESSION_KEY if lang == 'ar' else f'{SESSION_KEY}_{lang}'


def landing(request, lang='ar'):
    lang = _lang(lang)
    return render(request, _tpl('landing', lang), {
        'weeks': tajweed.weeks(lang), 'total': len(tajweed.lessons(lang)),
        'final_count': len(tajweed.final_questions(lang)), 'pass_mark': tajweed.PASS_MARK})


def lesson(request, n, lang='ar'):
    lang = _lang(lang)
    les = tajweed.lesson(n, lang)
    if not les:
        raise Http404
    ls = tajweed.lessons(lang)
    other = 'en' if lang == 'ar' else 'ar'
    quiz = [{'q': q['q'], 'options': q['options'], 'answer': q['answer'], 'why': q['why']} for q in les['quiz']]
    return render(request, _tpl('lesson', lang), {
        'les': les, 'total': len(ls), 'quiz': quiz, 'final_count': len(tajweed.final_questions(lang)),
        'prev': ls[n - 2] if n > 1 else None, 'next': ls[n] if n < len(ls) else None,
        'ALT_URL': tajweed.lesson(n, other)['url']})


def _final_ctx(lang, **extra):
    ctx = {'questions': tajweed.final_questions(lang), 'pass_mark': tajweed.PASS_MARK}
    ctx.update(extra)
    return ctx


@require_http_methods(['GET', 'POST'])
def final_test(request, lang='ar'):
    lang = _lang(lang)
    tpl, key = _tpl('final', lang), _session_key(lang)
    if request.method == 'GET':
        passed = request.session.get(key)
        if passed is not None and request.GET.get('cert'):
            return render(request, tpl, _final_ctx(lang, result={'pct': passed, 'passed': True}))
        return render(request, tpl, _final_ctx(lang))
    qs = tajweed.final_questions(lang)
    answers = {q['id']: request.POST.get('q_' + q['id'], '') for q in qs}
    pct, review, right, total = tajweed.grade(answers, lang)
    passed = pct >= tajweed.PASS_MARK
    if passed:
        request.session[key] = pct
    return render(request, tpl, _final_ctx(
        lang, result={'pct': pct, 'right': right, 'total': total, 'passed': passed, 'review': review}))


@require_POST
def issue(request, lang='ar'):
    lang = _lang(lang)
    key = _session_key(lang)
    pct = request.session.get(key)
    if pct is None:
        return redirect(_url_name('course_final', lang))
    p = request.POST
    if p.get('website'):  # فخ للروبوتات
        return redirect(_url_name('tajweed_course', lang))
    form = {'name': (p.get('name') or '').strip()[:60], 'phone': (p.get('phone') or '').strip()[:25],
            'country': (p.get('country') or '').strip()[:60], 'email': (p.get('email') or '').strip()[:120],
            'gender': 'f' if p.get('gender') == 'f' else 'm', 'contact_ok': bool(p.get('contact_ok'))}
    errors = {}
    if len(form['name']) < 3:
        errors['name'] = ERRORS[lang]['name']
    if len(re.sub(r'\D', '', form['phone'])) < 7:
        errors['phone'] = ERRORS[lang]['phone']
    if form['email']:
        try:
            validate_email(form['email'])
        except ValidationError:
            errors['email'] = ERRORS[lang]['email']
    if errors:
        return render(request, _tpl('final', lang),
                      _final_ctx(lang, result={'pct': pct, 'passed': True}, form=form, errors=errors))
    cert = (CourseCertificate.objects.filter(course='tajweed', lang=lang, phone=form['phone'], name=form['name']).first()
            or CourseCertificate.objects.create(course='tajweed', lang=lang, score=pct, **form))
    request.session.pop(key, None)
    try:
        from accounts.notifications import send_admin_notification
        send_admin_notification('🎓 حد خلّص كورس التجويد' + (' (الإنجليزي)' if lang == 'en' else ''),
                                f'{cert.name} ({cert.phone}) نجح بنسبة {pct}%' + (' ووافق نكلمه' if cert.contact_ok else ''),
                                'https://alagme.com/admin/courses/coursecertificate/')
    except Exception:
        log.exception('تنبيه شهادة الكورس فشل')
    return redirect(cert)


def certificate(request, code, lang='ar'):
    lang = _lang(lang)
    cert = get_object_or_404(CourseCertificate, code=(code or '').upper()[:12])
    if cert.lang != lang:
        return redirect(cert, permanent=True)
    other = None
    if cert.course != 'tajweed':
        other = next((c for c in engine.all_courses(lang) if c.meta['key'] == cert.course), None)
    return render(request, _tpl('certificate', lang), {'cert': cert, 'oc': other})


# ---------------- الكورسات التانية (/courses/<slug>/) -- courses/engine.py ----------------
from . import engine  # noqa: E402


def _course(slug, lang='ar'):
    try:
        c = engine.course(slug)
    except KeyError:
        raise Http404
    if c.lang != lang:
        raise Http404
    return c


def _ctpl(name, lang):
    return f'courses/c_{name}.html' if lang == 'ar' else f'{lang}/courses/c_{name}.html'


COURSE_GROUPS = [
    ('reading', '📖 القراءة والتجويد', ['noor-al-bayan', 'makharij', 'TAJWEED', 'waqf-ibtida']),
    ('hifz', '🧠 حفظ الأجزاء', ['juz-amma', 'juz-tabarak', 'juz-qad-sami']),
    ('kids', '🧒 كورسات الأطفال', ['salah-for-kids', 'arkan-for-kids', 'seerah-for-kids']),
]


def courses_index(request):
    by_slug = {c.slug: c for c in engine.all_courses()}
    groups = [{'key': k, 'title': t, 'items': [by_slug.get(s, s) for s in slugs if s == 'TAJWEED' or s in by_slug]}
              for k, t, slugs in COURSE_GROUPS]
    return render(request, 'courses/index.html', {'courses': engine.all_courses(), 'groups': groups})


def _links_mod():
    from learning import links
    return links


def c_landing(request, slug, lang='ar'):
    c = _course(slug, lang)
    return render(request, _ctpl('landing', lang), {
        'c': c, 'm': c.meta, 'weeks': c.weeks, 'total': c.total,
        'final_count': len(c.final_questions()), 'pass_mark': engine.PASS_MARK,
        'others': [o for o in engine.all_courses(lang) if o.slug != slug],
        'course_links': _links_mod().COURSE_LINKS.get(slug, []) if lang == 'ar' else []})


def c_lesson(request, slug, n, lang='ar'):
    c = _course(slug, lang)
    les = c.lesson(n)
    if not les:
        raise Http404
    quiz = [{'q': q['q'], 'options': q['options'], 'answer': q['answer'], 'why': q['why']} for q in les['quiz']]
    surah_links = []
    if lang == 'ar':
        for sn in (les.get('surahs') or [])[:3]:
            surah_links += _links_mod().surah_links(sn, exclude=('hifz',))
    from . import hifz_plan
    return render(request, _ctpl('lesson', lang), {
        'c': c, 'm': c.meta, 'les': les, 'total': c.total, 'quiz': quiz, 'final_count': len(c.final_questions()),
        'surah_links': surah_links,
        'hifz_h1': hifz_plan.h1(les, slug), 'hifz_plan': hifz_plan.plan(les, slug),
        'prev': c.lesson(n - 1) if n > 1 else None, 'next': c.lesson(n + 1)})


def _c_key(slug):
    return f'course_passed_{slug}'


def _c_final_ctx(c, **extra):
    ctx = {'c': c, 'm': c.meta, 'questions': c.final_questions(), 'pass_mark': engine.PASS_MARK}
    ctx.update(extra)
    return ctx


@require_http_methods(['GET', 'POST'])
def c_final(request, slug, lang='ar'):
    c = _course(slug, lang)
    key = _c_key(slug)
    if request.method == 'GET':
        passed = request.session.get(key)
        if passed is not None and request.GET.get('cert'):
            return render(request, _ctpl('final', lang), _c_final_ctx(c, result={'pct': passed, 'passed': True}))
        return render(request, _ctpl('final', lang), _c_final_ctx(c))
    answers = {q['id']: request.POST.get('q_' + q['id'], '') for q in c.final_questions()}
    pct, review, right, total = c.grade(answers)
    passed = pct >= engine.PASS_MARK
    if passed:
        request.session[key] = pct
    return render(request, _ctpl('final', lang), _c_final_ctx(
        c, result={'pct': pct, 'right': right, 'total': total, 'passed': passed, 'review': review}))


@require_POST
def c_issue(request, slug, lang='ar'):
    c = _course(slug, lang)
    key = _c_key(slug)
    pct = request.session.get(key)
    if pct is None:
        return redirect(f'{c.prefix}final-test/')
    p = request.POST
    if p.get('website'):
        return redirect(c.prefix)
    form = {'name': (p.get('name') or '').strip()[:60], 'phone': (p.get('phone') or '').strip()[:25],
            'country': (p.get('country') or '').strip()[:60], 'email': (p.get('email') or '').strip()[:120],
            'gender': 'f' if p.get('gender') == 'f' else 'm', 'contact_ok': bool(p.get('contact_ok'))}
    errors = {}
    if len(form['name']) < 3:
        errors['name'] = ERRORS[lang]['name']
    if len(re.sub(r'\D', '', form['phone'])) < 7:
        errors['phone'] = ERRORS[lang]['phone']
    if form['email']:
        try:
            validate_email(form['email'])
        except ValidationError:
            errors['email'] = ERRORS[lang]['email']
    if errors:
        return render(request, _ctpl('final', lang),
                      _c_final_ctx(c, result={'pct': pct, 'passed': True}, form=form, errors=errors))
    cert = (CourseCertificate.objects.filter(course=c.meta['key'], lang=lang, phone=form['phone'], name=form['name']).first()
            or CourseCertificate.objects.create(course=c.meta['key'], lang=lang, score=pct, **form))
    request.session.pop(key, None)
    try:
        from accounts.notifications import send_admin_notification
        send_admin_notification(f'🎓 حد خلّص {c.meta["title"]}',
                                f'{cert.name} ({cert.phone}) نجح بنسبة {pct}%' + (' ووافق نكلمه' if cert.contact_ok else ''),
                                'https://alagme.com/admin/courses/coursecertificate/')
    except Exception:
        log.exception('تنبيه شهادة الكورس فشل')
    return redirect(cert)
