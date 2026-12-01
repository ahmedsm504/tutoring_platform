"""كورس التجويد المجاني: صفحة الكورس (بتتفهرس)، 30 درس (noindex عشان متنافسش المقالات)،
اختبار نهائي بيتصحح على السيرفر، وشهادة بالاسم ورقم الواتساب (عميل محتمل للإدارة)."""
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


def landing(request):
    return render(request, 'courses/landing.html', {
        'weeks': tajweed.weeks(), 'total': len(tajweed.lessons()), 'final_count': len(tajweed.final_questions()),
        'pass_mark': tajweed.PASS_MARK})


def lesson(request, n):
    les = tajweed.lesson(n)
    if not les:
        raise Http404
    ls = tajweed.lessons()
    quiz = [{'q': q['q'], 'options': q['options'], 'answer': q['answer'], 'why': q['why']} for q in les['quiz']]
    return render(request, 'courses/lesson.html', {
        'les': les, 'total': len(ls), 'quiz': quiz, 'final_count': len(tajweed.final_questions()),
        'prev': ls[n - 2] if n > 1 else None, 'next': ls[n] if n < len(ls) else None})


def _final_ctx(**extra):
    ctx = {'questions': tajweed.final_questions(), 'pass_mark': tajweed.PASS_MARK}
    ctx.update(extra)
    return ctx


@require_http_methods(['GET', 'POST'])
def final_test(request):
    if request.method == 'GET':
        passed = request.session.get(SESSION_KEY)
        if passed is not None and request.GET.get('cert'):
            return render(request, 'courses/final.html', _final_ctx(result={'pct': passed, 'passed': True}))
        return render(request, 'courses/final.html', _final_ctx())
    qs = tajweed.final_questions()
    answers = {q['id']: request.POST.get('q_' + q['id'], '') for q in qs}
    pct, review, right, total = tajweed.grade(answers)
    passed = pct >= tajweed.PASS_MARK
    if passed:
        request.session[SESSION_KEY] = pct
    return render(request, 'courses/final.html', _final_ctx(
        result={'pct': pct, 'right': right, 'total': total, 'passed': passed, 'review': review}))


@require_POST
def issue(request):
    pct = request.session.get(SESSION_KEY)
    if pct is None:
        return redirect('course_final')
    p = request.POST
    if p.get('website'):  # فخ للروبوتات
        return redirect('tajweed_course')
    form = {'name': (p.get('name') or '').strip()[:60], 'phone': (p.get('phone') or '').strip()[:25],
            'country': (p.get('country') or '').strip()[:60], 'email': (p.get('email') or '').strip()[:120],
            'gender': 'f' if p.get('gender') == 'f' else 'm', 'contact_ok': bool(p.get('contact_ok'))}
    errors = {}
    if len(form['name']) < 3:
        errors['name'] = 'اكتب الاسم كما تريده على الشهادة.'
    if len(re.sub(r'\D', '', form['phone'])) < 7:
        errors['phone'] = 'اكتب رقم واتساب صحيح بكود الدولة.'
    if form['email']:
        try:
            validate_email(form['email'])
        except ValidationError:
            errors['email'] = 'الإيميل مش صحيح، أو سيبه فاضي.'
    if errors:
        return render(request, 'courses/final.html', _final_ctx(result={'pct': pct, 'passed': True}, form=form, errors=errors))
    cert = (CourseCertificate.objects.filter(course='tajweed', phone=form['phone'], name=form['name']).first()
            or CourseCertificate.objects.create(course='tajweed', score=pct, **form))
    request.session.pop(SESSION_KEY, None)
    try:
        from accounts.notifications import send_admin_notification
        send_admin_notification('🎓 حد خلّص كورس التجويد',
                                f'{cert.name} ({cert.phone}) نجح بنسبة {pct}%' + (' ووافق نكلمه' if cert.contact_ok else ''),
                                'https://alagme.com/admin/courses/coursecertificate/')
    except Exception:
        log.exception('تنبيه شهادة الكورس فشل')
    return redirect(cert)


def certificate(request, code):
    cert = get_object_or_404(CourseCertificate, code=(code or '').upper()[:12])
    return render(request, 'courses/certificate.html', {'cert': cert})
