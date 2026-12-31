import json
import os
from datetime import date

from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Max, Prefetch, Q
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import get_language, gettext
from django.views.decorators.http import require_POST

from chat.views import student_login_required
from core.models import Student, Teacher
from core.views import teacher_login_required

from . import quran, seo_focus, services
from .models import Homework, StudentActivity, Submission


def _reciters():
    # أسماء القرّاء بلغة الصفحة (بوابة الطالب ممكن تبقى إنجليزي/فرنساوي)
    from django.utils.translation import gettext
    return [(k, gettext(name)) for k, name in quran.RECITERS]


def _player_ctx(extra=None):
    ctx = {'reciters': _reciters(), 'default_reciter': quran.DEFAULT_RECITER,
           'quran_index': quran.display_index()}
    ctx.update(extra or {})
    return ctx


def _parse_hw_form(request, teacher):
    p = request.POST
    errors = []
    ids = [int(x) for x in p.getlist('students') if x.isdigit()]
    students = list(Student.objects.filter(teacher=teacher, pk__in=ids))
    if not students:
        errors.append('اختاري طالب واحد على الأقل.')
    kind = p.get('kind') if p.get('kind') in dict(Homework.KIND_CHOICES) else 'memorize'
    data = {'kind': kind, 'title': p.get('title', ''), 'instructions': p.get('instructions', '')}
    s = p.get('surah', '')
    if s.isdigit() and 1 <= int(s) <= 114:
        s = int(s)
        n = quran.ayah_count(s)
        a = int(p['ayah_from']) if p.get('ayah_from', '').isdigit() else 1
        b = int(p['ayah_to']) if p.get('ayah_to', '').isdigit() else n
        a, b = max(1, min(a, n)), max(1, min(b, n))
        if a > b:
            a, b = b, a
        data.update(surah=s, ayah_from=a, ayah_to=b)
    elif kind != 'other':
        errors.append('اختاري السورة والآيات.')
    if not data.get('surah') and not data['title'].strip() and not data['instructions'].strip():
        errors.append('اكتبي عنوان أو تعليمات للنشاط.')
    d = p.get('due_date', '')
    if d:
        try:
            data['due_date'] = date.fromisoformat(d)
        except ValueError:
            errors.append('تاريخ التسليم مش صحيح.')
    return students, data, errors


# =========================================================
# المعلمة
# =========================================================
@teacher_login_required
def teacher_list(request):
    teacher = request.user.teacher_profile
    f = request.GET.get('f', 'review')
    qs = (Homework.objects.filter(teacher=teacher).select_related('student')
          .prefetch_related('submissions'))
    sid = request.GET.get('student', '')
    if sid.isdigit():
        qs = qs.filter(student_id=sid)
    rows = list(qs[:300])
    pending = [h for h in rows if h.status() == 'submitted']
    if f == 'review':
        shown = pending
    elif f == 'open':
        shown = [h for h in rows if h.status() in ('new', 'redo')]
    else:
        shown = rows
    return render(request, 'learning/teacher_list.html', {
        'teacher': teacher, 'rows': shown, 'f': f, 'pending_count': len(pending),
        'students': Student.objects.filter(teacher=teacher).order_by('name'), 'sid': sid,
    })


@teacher_login_required
def teacher_new(request):
    teacher = request.user.teacher_profile
    students = Student.objects.filter(teacher=teacher, status='active').order_by('name')
    if not students.exists():
        students = Student.objects.filter(teacher=teacher).order_by('name')
    if request.method == 'POST':
        chosen, data, errors = _parse_hw_form(request, teacher)
        if not errors:
            try:
                created = services.create_homework(teacher=teacher, students=chosen, data=data,
                                                   teacher_audio=request.FILES.get('teacher_audio'))
            except services.Refused as e:
                errors.append(str(e))
            else:
                messages.success(request, f'تم إرسال الواجب لـ {len(created)} طالب، وهيوصلهم إشعار 🎉')
                return redirect('learning_teacher_list' if len(created) > 1 else 'learning_teacher_detail',
                                *([] if len(created) > 1 else [created[0].pk]))
        for e in errors:
            messages.error(request, e)
    pre = request.GET.get('student', '')
    return render(request, 'learning/teacher_new.html', _player_ctx({
        'teacher': teacher, 'students': students, 'kinds': Homework.KIND_CHOICES,
        'pre_student': int(pre) if pre.isdigit() else None, 'post': request.POST if request.method == 'POST' else {},
        'post_students': request.POST.getlist('students') if request.method == 'POST' else [],
        'today': timezone.localdate().isoformat(),
    }))


@teacher_login_required
def teacher_detail(request, pk):
    teacher = request.user.teacher_profile
    hw = get_object_or_404(Homework.objects.select_related('student'), pk=pk, teacher=teacher)
    latest = hw.latest()
    if request.method == 'POST':
        if not latest or latest.status != 'submitted':
            messages.error(request, 'مفيش تسليم مستني تصحيح.')
        else:
            try:
                services.review(latest, status=request.POST.get('status'), stars=request.POST.get('stars'),
                                feedback=request.POST.get('feedback'), feedback_audio=request.FILES.get('feedback_audio'),
                                teacher=teacher)
            except services.Refused as e:
                messages.error(request, str(e))
            else:
                messages.success(request, 'تم إرسال التصحيح للطالب ✓')
                nxt = (Submission.objects.filter(homework__teacher=teacher, status='submitted')
                       .order_by('submitted_at').values_list('homework_id', flat=True).first())
                if nxt and request.POST.get('next') == '1':
                    return redirect('learning_teacher_detail', nxt)
                return redirect('learning_teacher_detail', hw.pk)
    return render(request, 'learning/teacher_detail.html', _player_ctx({
        'teacher': teacher, 'hw': hw, 'latest': latest, 'subs': hw.submissions.all(),
        'verses': hw.verses(), 'role': 'teacher',
    }))


@teacher_login_required
@require_POST
def teacher_delete(request, pk):
    hw = get_object_or_404(Homework, pk=pk, teacher=request.user.teacher_profile)
    if hw.submissions.exists():
        messages.error(request, 'مينفعش تمسحي واجب الطالب سلّمه (الإدارة بتحتفظ بيه).')
        return redirect('learning_teacher_detail', pk)
    hw.delete()
    messages.success(request, 'تم مسح الواجب.')
    return redirect('learning_teacher_list')


# =========================================================
# الطالب
# =========================================================
@student_login_required
def student_list(request):
    student = request.user.core_student
    hws = list(Homework.objects.filter(student=student).select_related('teacher').prefetch_related('submissions')[:200])
    todo = [h for h in hws if h.status() in ('new', 'redo')]
    waiting = [h for h in hws if h.status() == 'submitted']
    done = [h for h in hws if h.status() == 'approved']
    return render(request, 'learning/student_list.html', {
        'student': student, 'todo': todo, 'waiting': waiting, 'done': done, 'st': services.stats(student)})


@student_login_required
def student_homework(request, pk):
    student = request.user.core_student
    hw = get_object_or_404(Homework.objects.select_related('teacher'), pk=pk, student=student)
    if request.method == 'POST':
        try:
            services.submit(hw, audio=request.FILES.get('audio'), note=request.POST.get('note'), user=request.user)
        except services.Refused as e:
            if request.headers.get('x-requested-with') == 'fetch':
                return JsonResponse({'ok': False, 'error': str(e)}, status=400)
            messages.error(request, str(e))
        else:
            if request.headers.get('x-requested-with') == 'fetch':
                return JsonResponse({'ok': True, 'points': services.POINTS_SUBMIT})
            messages.success(request, gettext('برافو! الواجب وصل لمعلمتك 🎉'))
        return redirect('learning_student_homework', hw.pk)
    if not hw.seen_at:
        Homework.objects.filter(pk=hw.pk).update(seen_at=timezone.now())
    hw.submissions.filter(reviewed_at__isnull=False, feedback_seen=False).update(feedback_seen=True)
    latest = hw.latest()
    return render(request, 'learning/student_homework.html', _player_ctx({
        'student': student, 'hw': hw, 'latest': latest, 'subs': hw.submissions.all(),
        'verses': hw.verses(), 'can_submit': hw.status() in ('new', 'redo'), 'role': 'student',
        'celebrate': bool(latest and latest.status == 'approved' and latest.reviewed_at and
                          (timezone.now() - latest.reviewed_at).days < 2),
    }))


@student_login_required
def student_listen(request):
    s = request.GET.get('s', '')
    return render(request, 'learning/student_listen.html', _player_ctx({
        'student': request.user.core_student, 'start_surah': int(s) if s.isdigit() and 1 <= int(s) <= 114 else None}))


@student_login_required
def student_games(request):
    student = request.user.core_student
    # الألعاب بتستخدم السور اللي الطالب بيحفظها (من واجباته) + جزء عم
    mine = list(Homework.objects.filter(student=student, surah__isnull=False)
                .values_list('surah', flat=True).distinct()[:30])
    pool = sorted(set(mine) | set(range(78, 115)) | {1})
    cfg = {'pool': pool, 'all_short': list(range(93, 115)), 'score_url': reverse('learning_api_score'),
           'reciter': quran.DEFAULT_RECITER}
    if get_language()[:2] in ('en', 'fr'):  # أسماء السور بحروف لاتيني في الألعاب
        cfg['names'] = {n: quran.display_name(n) for n in sorted(set(pool) | set(cfg['all_short']))}
    return render(request, 'learning/student_games.html', {
        'student': student, 'pool': [(n, quran.display_name(n)) for n in pool], 'mine': mine,
        'st': services.stats(student), 'cfg': cfg, 'reciters': _reciters()})


@student_login_required
def student_achievements(request):
    student = request.user.core_student
    recent = StudentActivity.objects.filter(student=student).exclude(points=0)[:25]
    return render(request, 'learning/student_achievements.html', {
        'student': student, 'st': services.stats(student), 'recent': recent, 'levels': services.LEVELS})


@student_login_required
@require_POST
def api_score(request):
    student = request.user.core_student
    try:
        data = json.loads(request.body or '{}')
    except ValueError:
        data = {}
    kind = 'listen' if data.get('kind') == 'listen' else 'game'
    try:
        pts = int(data.get('points', 0))
    except (TypeError, ValueError):
        pts = 0
    added = services.award(student, kind, str(data.get('detail', ''))[:60], pts)
    return JsonResponse({'ok': True, 'added': added, 'total': StudentActivity.total_points(student)})


# =========================================================
# ملفات الصوت (مش public - بنتأكد من الصلاحية)
# =========================================================
def _can_view(user, hw):
    if not user.is_authenticated or not user.is_active:
        return False
    if user.is_staff:
        return True
    if hasattr(user, 'core_student') and user.core_student.pk == hw.student_id:
        return True
    if hasattr(user, 'teacher_profile') and user.teacher_profile.pk == hw.teacher_id:
        return True
    if hasattr(user, 'supervisor_profile') and hw.teacher.supervisor_id == user.supervisor_profile.pk:
        return True
    return False


def audio(request, kind, pk):
    if kind == 'task':
        hw = get_object_or_404(Homework.objects.select_related('teacher'), pk=pk)
        f, mime = hw.teacher_audio, ''
    elif kind in ('sub', 'fb'):
        sub = get_object_or_404(Submission.objects.select_related('homework__teacher'), pk=pk)
        hw = sub.homework
        f, mime = (sub.audio, sub.audio_mime) if kind == 'sub' else (sub.feedback_audio, '')
    else:
        raise Http404
    if not f or not _can_view(request.user, hw):
        raise Http404
    try:
        fh = f.open('rb')
    except (FileNotFoundError, OSError, ValueError):
        raise Http404
    import mimetypes
    mime = mime or mimetypes.guess_type(f.name)[0] or 'audio/webm'
    resp = FileResponse(fh, content_type=mime, filename=os.path.basename(f.name))
    resp['Cache-Control'] = 'private, max-age=86400'
    resp['X-Content-Type-Options'] = 'nosniff'
    return resp


# =========================================================
# الإدارة: متابعة كل الواجبات
# =========================================================
@staff_member_required
def admin_list(request):
    qs = Homework.objects.select_related('student', 'teacher').prefetch_related('submissions')
    t = request.GET.get('teacher', '')
    if t.isdigit():
        qs = qs.filter(teacher_id=t)
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(student__name__icontains=q) | Q(title__icontains=q))
    rows = list(qs[:400])
    f = request.GET.get('f', '')
    if f:
        rows = [h for h in rows if h.status() == f or (f == 'overdue' and h.is_overdue())]
    agg = Submission.objects.aggregate(waiting=Count('id', filter=Q(status='submitted')),
                                       approved=Count('id', filter=Q(status='approved')))
    return render(request, 'learning/admin_list.html', {
        'rows': rows, 'teachers': Teacher.objects.order_by('name'), 't': t, 'q': q, 'f': f,
        'total': Homework.objects.count(), 'agg': agg,
    })


@staff_member_required
def admin_detail(request, pk):
    hw = get_object_or_404(Homework.objects.select_related('student', 'teacher'), pk=pk)
    return render(request, 'learning/admin_detail.html', _player_ctx({
        'hw': hw, 'latest': hw.latest(), 'subs': hw.submissions.all(), 'verses': hw.verses(), 'role': 'admin'}))


# =========================================================
# صفحات عامة للسيو: المصحف مكتوب + استماع
# =========================================================
def quran_index(request):
    return render(request, 'learning/quran_index.html', _player_ctx({'surahs': quran.index()}))


def kids_surahs(request):
    """فهرس شرح سور القرآن للأطفال: كل سورة لها مقال مبسط للطفل، مرتبة بترتيب المصحف."""
    kids = quran.kids_articles()
    rows = [dict(s, article=kids.get(s['id'])) for s in quran.index()]
    return render(request, 'learning/kids_surahs.html', {
        'rows': rows, 'with_article': [r for r in rows if r['article']], 'count': len(kids),
        'ALT_URL': '/en/quran/for-kids/'})


def quran_tracker(request):
    """متابعة الحفظ: الزائر يعلّم السور اللي حفظها وآخر مراجعة - محفوظة على جهازه (localStorage)"""
    return render(request, 'learning/quran_tracker.html', {'surahs': quran.index()})


def quran_review(request):
    """«راجع إيه النهارده؟»: ورد مراجعة يومي بالتكرار المتباعد من السور المعلّمة في متابعة الحفظ (على جهاز الزائر)"""
    from . import ayah
    names = {m['id']: m['name'] for m in quran.index()}
    units = [dict(u, name=names[u['s']]) for u in ayah.review_units()]
    return render(request, 'learning/quran_review.html', {'units': units, 'surahs': quran.index()})


def _surah_more(n):
    """روابط داخلية لصفحة السورة: الجزء، صفحة المصحف، النسخة الإنجليزي، والمواضيع"""
    from . import ayah
    from .topics import topics_for_surah
    return {'juz': ayah.juz_of(n, 1), 'page': ayah.page_of(n, 1), 'topics': topics_for_surah(n)}


def _clip_words(text, n):
    words = (text or '').split()
    return ' '.join(words[:n]) + (' …' if len(words) > n else '')


def surah_facts(n):
    """معلومات السورة من بيانات المصحف نفسها (مش من الذاكرة): الترتيب، عدد الآيات، مكية/مدنية، الجزء، الصفحات،
    سجدة التلاوة (علامة ۩ في مصحف المدينة)، وأول وآخر آية. ومنها أسئلة شائعة بإجابة مباشرة + FAQPage."""
    import json
    from . import ayah
    idx = quran.index()
    m = idx[n - 1]
    name, count = m['name'], m['count']
    kind = 'مكية' if m['type'] == 'meccan' else 'مدنية'
    j1, j2 = ayah.juz_of(n, 1), ayah.juz_of(n, count)
    p1, p2 = ayah.page_of(n, 1), ayah.page_of(n, count)
    first, last = quran.verses(n, 1, 1)[0][1], quran.verses(n, count, count)[0][1]
    sajda = [a for a, t in quran.verses(n, 1, count) if '۩' in t]
    prev_name = idx[n - 2]['name'] if n > 1 else ''
    next_name = idx[n]['name'] if n < 114 else ''
    juz_txt = f'الجزء {j1}' if j1 == j2 else f'من الجزء {j1} إلى الجزء {j2}'
    page_txt = f'صفحة {p1}' if p1 == p2 else f'من صفحة {p1} إلى صفحة {p2}'
    order = f'سورة {name} هي السورة رقم {n} في ترتيب المصحف'
    if prev_name and next_name:
        order += f'، بعد سورة {prev_name} وقبل سورة {next_name}.'
    elif next_name:
        order += f'، وهي أول سورة في المصحف وبعدها سورة {next_name}.'
    else:
        order += f'، وهي آخر سورة في المصحف وقبلها سورة {prev_name}.'
    if sajda:
        sajda_ans = ('نعم، في سورة ' + name + ' سجدة تلاوة في '
                     + ('الآية ' + str(sajda[0]) if len(sajda) == 1 else 'الآيتين ' + ' و'.join(map(str, sajda)))
                     + '، وعليها علامة السجدة ۩ في مصحف المدينة.')
    else:
        sajda_ans = f'لا، ليس في سورة {name} موضع سجدة تلاوة في مصحف المدينة النبوية.'
    plain_first, plain_last = ayah.plain(n, 1), ayah.plain(n, count)
    faq = [
        (f'كم عدد آيات سورة {name}؟', f'عدد آيات سورة {name} {quran.ayat_text(count)}، بعدّ أهل الكوفة الذي عليه مصحف رواية حفص.'),
        (f'هل سورة {name} مكية أم مدنية؟', f'سورة {name} سورة {kind} حسب تصنيف مصحف المدينة النبوية.'),
        (f'في أي جزء سورة {name}؟', f'سورة {name} ' + (f'في الجزء {j1} من القرآن الكريم.' if j1 == j2
                                                      else f'تبدأ في الجزء {j1} وتنتهي في الجزء {j2}.')),
        (f'في أي صفحة سورة {name} في المصحف؟', f'سورة {name} في مصحف المدينة (604 صفحات) ' + (
            f'في صفحة {p1}.' if p1 == p2 else f'تبدأ في صفحة {p1} وتنتهي في صفحة {p2}.')),
        (f'ما ترتيب سورة {name} في المصحف؟', order),
        (f'هل في سورة {name} سجدة؟', sajda_ans),
        (f'ما أول آية في سورة {name}؟', f'أول آية في سورة {name}: «{plain_first}».'),
    ]
    if count > 1:
        faq.append((f'ما آخر آية في سورة {name}؟', f'آخر آية في سورة {name} (الآية {count}): «{plain_last}».'))
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    return {
        'kind': kind, 'juz_txt': juz_txt, 'page_txt': page_txt, 'j1': j1, 'p1': p1, 'sajda': sajda,
        'first': first, 'last': last, 'count': count, 'faq': faq,
        'faq_ld': json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c'),
    }


def quran_surah(request, n):
    if not 1 <= n <= 114:
        raise Http404
    s = quran.surah(n)
    idx = quran.index()
    meta = idx[n - 1]
    rec = request.GET.get('r')
    related = [('/quran/khatma/', 'حاسبة ختم القرآن: جدول ختمتك يوم بيوم'),
               ('/quran/hifz-plan/', 'خطة حفظ القرآن: كم صفحة تحفظ يوميًا؟'),
               ('/blog/how-to-memorize-quran-plan/', 'كيف تحفظ القرآن وتثبّته: خطة خطوة بخطوة'),
               ('/blog/madd-types-tajweed/', 'أنواع المد في التجويد وعدد حركاته')]
    if n == 1:
        related.insert(0, ('/blog/common-mistakes-surat-al-fatiha/', 'أخطاء شائعة في قراءة سورة الفاتحة وتصحيحها'))
    elif n >= 78:
        related.insert(0, ('/blog/juz-amma-plan-for-kids/', 'جدول حفظ جزء عمّ للأطفال في 6 أشهر'))
    else:
        related.insert(0, ('/blog/quran-revision-system/', 'كيف تراجع حفظك ولا تنساه'))
    related.append((reverse('quran_tracker'), 'متابعة حفظ القرآن: سجّل السور اللي حفظتها ومواعيد مراجعتها'))
    related = [(_live_blog_url(u), t) for u, t in related]
    return render(request, 'learning/quran_surah.html', _player_ctx({
        'surah': s, 'meta': meta, 'verses': list(enumerate(s['verses'], start=1)), 'ALT_URL': f'/en/quran/{n}/',
        'surah_more': _surah_more(n),
        'prev': idx[n - 2] if n > 1 else None, 'next': idx[n] if n < 114 else None,
        'reciter_name': quran.RECITER_NAMES.get(rec or '', quran.RECITER_NAMES[quran.DEFAULT_RECITER]),
        'audio_first': quran.audio_url(quran.DEFAULT_RECITER, n, 1), 'related': related,
        'surah_articles': quran.surah_articles(n),
        'kids_article': quran.kids_articles().get(n),
        'surah_questions': _surah_questions(meta['name']),
        'hifz_url': _hifz_url(n),
        'surah_links': _surah_links(n, exclude=('mushaf', 'hifz', 'kids')),
        'facts': surah_facts(n),
    }))


def quran_ayah(request, n, a):
    """صفحة لكل آية: النص العثماني + الاستماع + التفسير الميسر + التنقل (learning/ayah.py)"""
    from . import ayah
    from .topics import topics_for
    if not ayah.exists(n, a):
        raise Http404
    from blog.word_guides import for_verse
    info = ayah.info(n, a)
    return render(request, 'learning/quran_ayah.html', _player_ctx({
        'word_guides': for_verse(n, a),
        'ay': info, 'meta': info['meta'], 'tafsir_source': ayah.tafsir_source(), 'ALT_URL': f'/en/quran/{n}/{a}/',
        'focus_noindex': not seo_focus.ayah_indexed(n, a),
        'where': quran.where_label(n, a), 'question_text': _clip_words(info['plain'], 14),
        'cited': ayah.articles_for(n, a),
        'ayah_topics': topics_for(n, a),
        'hifz_url': _hifz_url(n),
        'surah_links': _surah_links(n, exclude=('kids',)),
    }))


def quran_surah_tafsir(request, n):
    """تفسير السورة كاملة آية آية بالتفسير الميسر"""
    from . import ayah
    if not 1 <= n <= 114:
        raise Http404
    idx = quran.index()
    meta = idx[n - 1]
    first = ayah.plain(n, 1)
    desc = f'تفسير سورة {meta["name"]} كاملة آية آية بالتفسير الميسر لمجمع الملك فهد، مع نص كل آية بالرسم العثماني ورابط للاستماع ({meta["count"]} آية).'
    return render(request, 'learning/quran_tafsir.html', {
        'meta': meta, 'rows': ayah.surah_tafsir(n), 'desc': desc[:160], 'first': first,
        'tafsir_source': ayah.tafsir_source(), 'juz': ayah.juz_of(n, 1), 'page': ayah.page_of(n, 1),
        'has_tafsir': bool(ayah.tafsir(n, 1)),
        'prev': idx[n - 2] if n > 1 else None, 'next': idx[n] if n < 114 else None,
        'blog': quran.surah_articles(n, limit=4), 'cited': ayah.articles_for_surah(n, limit=6),
        'hifz_url': _hifz_url(n), 'surah_more': _surah_more(n), 'kids': quran.kids_articles().get(n),
        'ALT_URL': f'/en/quran/{n}/',
    })


def tajweed_index(request):
    """«أحكام التجويد في سور القرآن»: كل سورة وعدد أحكامها، وكل سورة ليها صفحة استخراج"""
    from . import tajweed
    rows = []
    for m in quran.index():
        c = tajweed.counts(m['id'])
        rows.append({'id': m['id'], 'name': m['name'], 'ayat': m['count'], 'noon': c.get('noon', 0),
                     'meem': c.get('meem', 0), 'madd': c.get('madd', 0), 'qalqala': c.get('qalqala', 0)})
    rule_groups = [(title, [(name, slug) for _, grp, name, _, slug in tajweed.RULES if grp == key])
                   for key, title in tajweed.GROUP_NAMES]
    return render(request, 'learning/tajweed_index.html', {'rows': rows, 'rule_groups': rule_groups})


def quran_surah_tajweed(request, n):
    """استخراج أحكام التجويد من السورة كلها (learning/tajweed.py) بأمثلتها وأرقام آياتها"""
    from . import tajweed
    if not 1 <= n <= 114:
        raise Http404
    idx = quran.index()
    meta = idx[n - 1]
    lead, desc = tajweed.page_text(n)
    groups = tajweed.summary(n)
    arts = quran.surah_articles(n, limit=12)
    applied = [(u, t) for u, t in arts if 'تجويد' in t][:3]
    return render(request, 'learning/quran_tajweed.html', {
        'meta': meta, 'groups': groups, 'lead': lead, 'desc': desc, 'total': sum(g['count'] for g in groups),
        'dedicated': tajweed.dedicated_articles().get(n), 'applied': applied,
        'blog': [(u, t) for u, t in arts if 'تجويد' not in t][:4],
        'prev': idx[n - 2] if n > 1 else None, 'next': idx[n] if n < 114 else None,
        'hifz_url': _hifz_url(n), 'surah_more': _surah_more(n),
    })


def quran_page(request, p):
    """صفحة من صفحات مصحف المدينة (1–604) مكتوبة، ومع كل آية تفسيرها"""
    from . import ayah, mushaf
    if not 1 <= p <= mushaf.TOTAL_PAGES:
        raise Http404
    d = ayah.mushaf_page(p)
    segs = [dict(g, rows=[(a, t, ayah.tafsir(g['s'], a)) for a, t in g['verses']]) for g in d['segs']]
    return render(request, 'learning/quran_page.html', {
        'd': d, 'segs': segs, 'total': mushaf.TOTAL_PAGES, 'tafsir_source': ayah.tafsir_source(),
        'share_title': f'صفحة {p} من المصحف الشريف مكتوبة', 'focus_noindex': not seo_focus.page_indexed(p),
        'prev': p - 1 if p > 1 else None, 'next': p + 1 if p < mushaf.TOTAL_PAGES else None})


def quran_pages(request):
    from . import ayah
    p = request.GET.get('p', '')
    if p.isdigit() and 1 <= int(p) <= 604:
        from django.shortcuts import redirect
        return redirect('quran_page', p=int(p))
    juzs = [dict(d, pages=list(range(d['pages'][0], d['pages'][1] + 1))) for d in ayah.juz_list()]
    return render(request, 'learning/quran_pages.html', {'juzs': juzs})


def quran_topics(request):
    """«آيات عن …»: فهرس المواضيع (learning/topics.py)"""
    from . import topics
    return render(request, 'learning/quran_topics.html', {'topics': topics.all_topics(), 'ALT_URL': '/en/quran/topics/'})


def quran_topic(request, slug):
    from . import ayah, topics
    t = topics.topic(slug)
    if not t:
        raise Http404
    return render(request, 'learning/quran_topic.html', {
        't': t, 'others': [x for x in topics.all_topics() if x['slug'] != slug],
        'tafsir_source': ayah.tafsir_source(), 'ALT_URL': f'/en/quran/topics/{slug}/'})


def quran_tafsir_index(request):
    """فهرس التفسير الميسر: رابط لتفسير كل سورة كاملة"""
    return render(request, 'learning/quran_tafsir_index.html', {'surahs': quran.index()})


def quran_juz_index(request):
    from . import ayah
    from . import juz_info
    return render(request, 'learning/quran_juz_index.html', {
        'juzs': ayah.juz_list(), 'faq': juz_info.index_faq(), 'faq_ld': juz_info.index_jsonld(),
        'articles': juz_info.index_articles(), 'ALT_URL': '/en/quran/juz/'})


def quran_juz(request, j):
    """الجزء مكتوب كامل بالرسم العثماني، وكل آية رابط لتفسيرها"""
    from . import ayah
    if not 1 <= j <= 30:
        raise Http404
    from . import juz_info
    d = ayah.juz(j)
    return render(request, 'learning/quran_juz.html', {
        'd': d, 'prev': ayah.juz(j - 1) if j > 1 else None, 'next': ayah.juz(j + 1) if j < 30 else None,
        'faq': juz_info.faq(j), 'faq_ld': juz_info.faq_jsonld(j), 'articles': juz_info.articles(j),
        'ALT_URL': f'/en/quran/juz/{j}/'})


def quran_search(request):
    """البحث عن آية بكلمة منها. «البقرة 255» أو «2:255» بيودّي على صفحة الآية على طول."""
    from django.shortcuts import redirect
    from . import ayah
    q = (request.GET.get('q') or '').strip()[:80]
    ref = ayah.lookup_ref(q) if q else None
    if ref:
        return redirect(ayah.url(*ref))
    total, results = ayah.search(q) if q else (0, [])
    resp = render(request, 'learning/quran_search.html', {
        'q': q, 'total': total, 'results': results,
        'examples': ['الصبر', 'رب اشرح لي صدري', 'ومن يتق الله', 'إن مع العسر يسرا', 'الكهف 10', 'آية الكرسي'],
    })
    if q:
        resp['X-Robots-Tag'] = 'noindex, follow'
    return resp


def asma_allah(request):
    """أسماء الله الحسنى ومعانيها بالدليل من القرآن والسنة + لعبة المعاني (learning/asma.py)"""
    from . import asma
    names = asma.names()
    game = [{'name': d['name'], 'meaning': d['meaning']} for d in names if d['name'] != 'الله']
    ayah_180 = dict(quran.verses(7, 180, 180))[180]
    asma_ayah = ' '.join(ayah_180.split()[:5]).rstrip('ۖۗۚۛۙۘ')
    return render(request, 'learning/asma_allah.html', {'names': names, 'game': game, 'asma_ayah': asma_ayah})


def kids_nawawi(request):
    """الأربعون النووية بشرح مبسط للأطفال والأسرة (learning/nawawi.py)"""
    from . import nawawi
    return render(request, 'learning/kids_nawawi.html', {'hadiths': nawawi.hadiths(), 'note': nawawi.NOTE})


def kids_nawawi_hadith(request, n):
    from . import nawawi
    h = nawawi.get(n)
    if not h:
        raise Http404
    hs = nawawi.hadiths()
    desc = f'شرح حديث «{h["title"]}» للأطفال بأسلوب مبسط: الحديث رقم {n} من الأربعين النووية بنصه وتخريجه، ودروس نتعلمها وسؤال.'
    if len(desc) > 158:
        desc = f'شرح حديث «{h["title"]}» للأطفال: الحديث {n} من الأربعين النووية بنصه وتخريجه ودروسه.'
    return render(request, 'learning/kids_nawawi_hadith.html', {
        'h': h, 'desc': desc[:160], 'note': nawawi.NOTE,
        'prev': hs[n - 2] if n > 1 else None, 'next': hs[n] if n < len(hs) else None})


def adhkar_index(request):
    """الأذكار اليومية للكبار: الصباح والمساء وبعد الصلاة والنوم + السبحة (learning/adhkar.py)"""
    from . import adhkar
    return render(request, 'learning/adhkar_index.html', {'pages': adhkar.all_pages()})


def adhkar_page(request, slug):
    from . import adhkar
    p = adhkar.page(slug)
    if not p:
        raise Http404
    others = [x for x in adhkar.all_pages() if x['slug'] != slug]
    faq = adhkar.faq(slug)
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    from blog.models import Post
    wanted = adhkar.ARTICLES.get(slug, [])
    found = {x.slug: x for x in Post.objects.filter(slug__in=wanted, status='published').only('slug', 'title')}
    return render(request, 'learning/adhkar_page.html', {
        'p': p, 'others': others, 'faq': faq, 'steps': adhkar.steps(slug),
        'faq_ld': json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c'),
        'articles': [found[x] for x in wanted if x in found]})


def adhkar_tasbeeh(request):
    from . import adhkar
    return render(request, 'learning/adhkar_tasbeeh.html', {'tasbeeh': adhkar.TASBEEH, 'pages': adhkar.all_pages()})


def _surah_links(n, exclude=()):
    from .links import surah_links
    return surah_links(n, exclude=exclude)


def _hifz_url(n):
    from .surah_hifz import course_day
    from .surah_hifz_intro import INTRO
    return f'/quran/{n}/hifz/' if n in INTRO else course_day(n)


def quran_surah_hifz(request, n):
    """«طريقة حفظ سورة X»: خطة محسوبة بالأيام، ومتشابهات السورة، والآيات المتكررة (learning/surah_hifz.py).
    السور اللي ليها يوم في كورس حفظ بتتحوّل لليوم ده (فيه نفس الحاجة وأكتر)."""
    from django.shortcuts import redirect
    from . import surah_hifz as sh
    from .surah_hifz_intro import INTRO
    if not 1 <= n <= 114:
        raise Http404
    day = sh.course_day(n)
    if day:
        return redirect(day, permanent=True)
    if n not in INTRO:
        raise Http404
    f = sh.facts(n)
    plans = sh.plans(n)
    medium = plans[1]
    faq = [
        (f'في كم يوم أحفظ سورة {f["name"]}؟',
         f'سورة {f["name"]} حوالي {f["pages"]} صفحة ({quran.ayat_text(f["count"])}). بمعدل نصف صفحة يوميًا مع يوم مراجعة كل 5 أيام تحفظها في '
         f'{medium["total_days"]} يومًا تقريبًا، وبمعدل صفحة يوميًا في {plans[2]["total_days"]} يومًا، وبمعدل ربع صفحة في {plans[0]["total_days"]} يومًا.'),
        (f'كم عدد آيات سورة {f["name"]}؟', f'سورة {f["name"]} {quran.ayat_text(f["count"])}، وعدد كلماتها {f["words"]} كلمة تقريبًا، '
                                          f'وتبدأ في الصفحة {f["page_from"]} من مصحف المدينة.'),
        (f'هل سورة {f["name"]} مكية أم مدنية؟', f'سورة {f["name"]} {f["type_ar"]}، وترتيبها {f["n"]} في المصحف.'),
        (f'ما أطول آية في سورة {f["name"]}؟', f'أطول آية فيها الآية {f["longest"]} ({f["longest_words"]} كلمة). قسّمها عند الحفظ إلى جملتين أو ثلاث.'),
    ]
    related = [(u, t) for u, t in quran.surah_articles(n)]
    if n == 2:
        related.insert(0, ('/blog/surah-al-baqarah-hifz-plan/', 'خطة حفظ سورة البقرة في 100 يوم'))
    return render(request, 'learning/surah_hifz.html', {
        'f': f, 'intro': INTRO[n], 'plans': plans, 'similar': sh.similar(n), 'repeats': sh.repeats(n),
        'faq': faq, 'related': related[:6], 'kids_article': quran.kids_articles().get(n),
        'surah_links': _surah_links(n, exclude=('mushaf', 'hifz', 'kids')),
        'prev': n - 1 if n > 1 and (n - 1) in INTRO else None, 'next': n + 1 if (n + 1) in INTRO else None,
        'prev_name': quran.surah_name(n - 1) if n > 1 else '', 'next_name': quran.surah_name(n + 1) if n < 114 else '',
    })


def surah_hifz_index(request):
    """فهرس «طريقة حفظ سور القرآن»: كل السور، والسور اللي ليها يوم في كورس بتروح لليوم ده"""
    from . import surah_hifz as sh
    from .surah_hifz_intro import INTRO
    rows = []
    for m in quran.index():
        n = m['id']
        url = f'/quran/{n}/hifz/' if n in INTRO else sh.course_day(n)
        if url:
            rows.append({'n': n, 'name': m['name'], 'count': m['count'], 'url': url,
                         'pages': sh.facts(n)['pages'], 'course': n not in INTRO})
    return render(request, 'learning/surah_hifz_index.html', {'rows': rows})


def _live_blog_url(url):
    """لينك لمقال اتدمج في صفحة شاملة -> لينك مباشر للقسم (من غير 301 يعدّي عليه جوجل)"""
    from blog.views import merged_redirects
    from urllib.parse import quote
    if url.startswith('/blog/'):
        target = merged_redirects().get(url[6:].strip('/'))
        if target:
            slug, _, anchor = target.partition('#')
            return f'/blog/{slug}/' + (f'#{quote(anchor)}' if anchor else '')
    return url


def _surah_questions(name, limit=5):
    """أسئلة الموقع عن السورة (اللي إجابتها موسعة الأول) عشان صفحة المصحف تلينك عليها"""
    from qna.models import PublicQuestion
    from qna.views import question_redirects
    qs = (PublicQuestion.objects.filter(status='approved', official_answer__isnull=False, title__contains=f'سورة {name}')
          .exclude(slug__in=list(question_redirects())).select_related('official_answer')[:20])
    qs = sorted(qs, key=lambda q: not q.is_indexable)
    return [(reverse('qna:question_detail', args=[q.slug]), q.title) for q in qs[:limit]]


def tasmee(request):
    """تسميع القرآن بالصوت: الآيات مخفية وبتظهر وانت بتقرا من حفظك (static/js/tasmee.js).
    ?s=رقم السورة&from=&to= بتختار الآيات من الأول (الرابط الأساسي هو الـ canonical)."""
    idx = quran.index()
    return render(request, 'learning/tasmee.html', {
        'tm_index': [[s['id'], s['name'], s['count']] for s in idx],
        'popular': [(n, idx[n - 1]['name']) for n in (1, 67, 18, 36, 55, 56, 78, 87, 112)],
    })


def kids_corner(request):
    """ركن الأطفال: حكايات القرآن اللي في المدونة + 3 أسئلة لكل حكاية. النجوم بتتحفظ على جهاز الطفل،
    والشهادة بالاسم بتتعمل في المتصفح وتتطبع (مفيش أي بيانات عن الطفل بتتبعت للسيرفر)."""
    from . import kids_stories as ks
    stories = ks.stories()
    return render(request, 'learning/kids_corner.html', {
        'stories': stories, 'max_stars': ks.max_stars(), 'cert_stars': ks.STARS_FOR_CERTIFICATE,
        'anbiya': [s for s in stories if s['section'] == 'anbiya'], 'qasas': [s for s in stories if s['section'] != 'anbiya'],
        'story_count': len(stories), 'surah_count': len(ks.surah_sets()),
        'quiz_data': {s['id']: s['quiz'] for s in stories}})


def _kids_ctx(sets, lang='ar', **extra):
    """السياق المشترك لصفحات ركن الأطفال الفرعية: النجوم كلها في مخزن واحد والشهادة في /kids/"""
    from . import kids_stories as ks
    return dict(extra, sets=sets, max_stars=ks.max_stars(lang), cert_stars=ks.STARS_FOR_CERTIFICATE,
                quiz_data={s['id']: s['quiz'] for s in sets})


def _kids_tpl(name, lang):
    return f'en/kids_{name}.html' if lang == 'en' else f'learning/kids_{name}.html'


def kids_surah_quiz(request):
    """مسابقة سور القرآن للأطفال: 3 أسئلة على كل مقال «سورة … للأطفال»"""
    from . import kids_stories as ks
    return render(request, 'learning/kids_surah_quiz.html', _kids_ctx(ks.surah_sets()))


def kids_adab(request, lang='ar'):
    """آداب الطفل المسلم: كل أدب بدليله و3 أسئلة بالنجوم"""
    from . import kids_activities as ka
    return render(request, _kids_tpl('adab', lang), _kids_ctx(ka.adab(lang), lang))


def kids_adhkar(request, lang='ar'):
    """أذكار الطفل اليومية: قائمة تعلّم عليها كل يوم (على جهاز الطفل) + أسئلة بالنجوم"""
    from . import kids_activities as ka
    return render(request, _kids_tpl('adhkar', lang), _kids_ctx(ka.adhkar_quiz(lang), lang, adhkar=ka.adhkar(lang),
                                                                   adhkar_count=ka.adhkar_count()))


def kids_games(request, lang='ar'):
    """ألعاب ركن الأطفال: رتّب الآيات، وخمّن النبي"""
    from . import kids_activities as ka
    games = {'order': ka.order_game(lang), 'guess': ka.prophet_game(lang)}
    extra = {}
    from . import kids_games2 as g2
    if lang == 'ar':
        games.update(complete=g2.complete_game(), match=g2.match_game(), memory=g2.memory_game())
    else:
        games.update(complete=g2.complete_game('en'), memory=g2.memory_game('en'))
    extra = {'daily': g2.daily(timezone.localdate(), lang)}
    return render(request, _kids_tpl('games', lang), _kids_ctx(
        [], lang, games=games, order_count=len(ka.ORDER_SURAHS), guess_count=len(ka.PROPHETS), **extra))


def kids_questions(request, lang='ar'):
    """بنك الأسئلة الدينية للأطفال: المواضيع ومسابقات المواسم ومولّد المسابقات المطبوعة (عربي وإنجليزي)"""
    from . import kids_stories as ks, qbank
    all_topics = qbank.topics(lang)
    tpl = 'en/kids_questions.html' if lang == 'en' else 'learning/kids_questions.html'
    return render(request, tpl, {
        'all_topics': all_topics, 'topics': [t for t in all_topics if not t.get('season')], 'seasons': [t for t in all_topics if t.get('season')],
        'total': qbank.total(lang), 'max_stars': ks.max_stars(lang), 'cert_stars': ks.STARS_FOR_CERTIFICATE,
        'ALT_URL': '/kids/questions/' if lang == 'en' else '/en/kids/questions/'})


def kids_questions_topic(request, slug, lang='ar'):
    """صفحة موضوع: الأسئلة بإجاباتها ودليلها (ظاهرة لولي الأمر وللبحث) والطفل يجاوب ويكسب نجوم كل 3 أسئلة"""
    from . import kids_stories as ks, qbank
    if slug not in qbank.by_slug(lang):
        raise Http404
    t = qbank.topic(slug, lang)
    others = [o for o in qbank.topics(lang) if o['slug'] != slug]
    from .links import TOPIC_LINKS
    ctx = {'t': t, 'others': others, 'topic_links': TOPIC_LINKS.get(slug, []) if lang == 'ar' else [],
           'max_stars': ks.max_stars(lang), 'cert_stars': ks.STARS_FOR_CERTIFICATE}
    alt = qbank.counterpart(slug, lang)
    if alt:
        ctx['ALT_URL'] = alt
    tpl = 'en/kids_questions_topic.html' if lang == 'en' else 'learning/kids_questions_topic.html'
    return render(request, tpl, ctx)


def kids_questions_print(request, lang='ar'):
    """مولّد مسابقات مطبوعة: يختار المعلم/ولي الأمر المواضيع والسن والعدد، والورقة بتتعمل في المتصفح وتتطبع"""
    from . import qbank
    tpl = 'en/kids_questions_print.html' if lang == 'en' else 'learning/kids_questions_print.html'
    return render(request, tpl, {'topics': qbank.topics(lang), 'bank': qbank.bank(lang), 'total': qbank.total(lang),
                                 'ALT_URL': '/kids/questions/printable/' if lang == 'en' else '/en/kids/questions/printable/'})


def kids_worksheets(request):
    """مكتبة أوراق العمل للطباعة: أوراق عامة + ورقة لكل سورة من جزء عمّ والفاتحة"""
    from . import worksheets as ws
    gen, sur = ws.all_sheets()
    groups = [('الفاتحة وجزء عمّ', [x for x in sur if x['n'] == 1 or x['n'] >= 78]),
              ('جزء تبارك', [x for x in sur if 67 <= x['n'] <= 77]),
              ('جزء قد سمع', [x for x in sur if 58 <= x['n'] <= 66])]
    return render(request, 'learning/worksheets.html', {'general': gen, 'surahs': sur, 'groups': groups})


def kids_worksheet(request, slug):
    """ورقة عمل واحدة جاهزة للطباعة (A4)"""
    from . import worksheets as ws
    g = ws.general(slug)
    if g:
        return render(request, 'learning/worksheet.html', {'w': g})
    n = ws.surah_slug_map().get(slug)
    if not n:
        raise Http404
    sheet = ws.surah_sheet(n)
    idx = ws.SURAH_SHEETS.index(n)
    near = [ws.surah_sheet(m) for m in ws.SURAH_SHEETS[max(0, idx - 3):idx + 4] if m != n]
    from .links import surah_links
    from .planner_content import _faq_ld
    faq = ws.surah_faq(sheet)
    return render(request, 'learning/worksheet.html', {'w': dict(sheet, kind='surah'), 'near': near, 'faq': faq,
                                                       'faq_ld': json.dumps(_faq_ld(faq), ensure_ascii=False).replace('<', '\\u003c'),
                                                       'surah_links': surah_links(n, exclude=('sheet',))})


def halaqa_schedule(request):
    """مولّد جدول الحلقة للمعلم: المقرر ومقدار الحفظ وأيام الحلقة، ويطلع جدول حصص بالتاريخ (حفظ جديد + مراجعة)
    وخانات للطلاب، جاهز للطباعة. الحساب كله في المتصفح من عدد آيات كل سورة."""
    idx = quran.index()
    return render(request, 'learning/halaqa_schedule.html', {
        'surahs': [{'n': s['id'], 'name': s['name'], 'count': s['count']} for s in idx]})


def kids_school(request):
    """«مدرسة العجمي للأطفال»: مستوى الطفل حسب نجومه، والأوسمة (كل قسم في ركن الأطفال وسام)، وسلاسل الأيام.
    كل التقدم على جهاز الطفل (localStorage)، والصفحة بتحسبه في المتصفح من إعدادات الأقسام دي."""
    from . import kids_games2 as g2, kids_stories as ks
    cfg = g2.school_config()
    return render(request, 'learning/kids_school.html', {'cfg': cfg, 'levels': cfg['levels'], 'cats': cfg['cats'],
                                                         'max_stars': ks.max_stars(), 'cert_stars': ks.STARS_FOR_CERTIFICATE})


def journey(request, lang='ar'):
    """«رحلتي»: تقدّم الزائر في كل الأدوات المجانية في صفحة واحدة. التقدم نفسه محفوظ على جهازه (static/js/journey.js
    بيقراه)، ومسابقة رمضان بس من السيرفر (كوكي المتسابق). صفحة شخصية: noindex."""
    from django.urls import reverse
    en = lang == 'en'
    contest = None
    if not en:
        try:
            from contest.views import _me, competition
            comp = competition()
            p = _me(request, comp)
            if p:
                contest = {'name': p.name, 'points': p.points, 'days': p.days_active, 'rank': p.rank()}
        except Exception:
            contest = None
    if en:
        from core.en_content import SURAH_EN
        names = [tr for tr, _ in SURAH_EN]
    else:
        names = [s['name'] for s in quran.index()]
    n = 'en_' if en else ''
    urls = {'course': reverse(n + 'tajweed_course'), 'tasmee': reverse(n + 'quran_tasmee'), 'kids': reverse(n + 'kids_corner'),
            'quiz': reverse(n + 'weekly_quiz'), 'juz': reverse(n + 'juz_amma_challenge')}
    if not en:
        urls['tracker'] = reverse('quran_tracker')
    from . import kids_stories, weekly_quiz as wq
    cfg = {'urls': urls, 'names': names, 'kids_max': kids_stories.max_stars(lang), 'kids_cert': kids_stories.STARS_FOR_CERTIFICATE,
           'week': wq.week_number(timezone.localdate())}
    if not en:
        from courses.engine import all_courses
        cfg['courses'] = [{'key': f'course-{c.slug}-v1', 'title': c.meta['short'], 'total': c.total, 'url': c.prefix}
                          for c in all_courses()]
    return render(request, 'en/journey.html' if en else 'learning/journey.html', {'cfg': cfg, 'contest': contest})


def weekly_quiz(request, lang='ar'):
    """مسابقة الجمعة العائلية: 7 أسئلة جديدة كل جمعة (learning/weekly_quiz.py)، وإجابات الأسبوع اللي فات"""
    from . import weekly_quiz as wq
    today = timezone.localdate()
    n = wq.week_number(today)
    nxt = wq.week_start(n + 1)
    return render(request, 'en/weekly_quiz.html' if lang == 'en' else 'learning/weekly_quiz.html', {
        'n': n, 'questions': wq.questions(n, lang), 'prev': wq.questions(n - 1, lang) if n > 1 else [],
        'week_start': wq.week_start(n), 'next_friday': nxt, 'days_left': (nxt - today).days,
        'quiz_data': {'week': n, 'questions': wq.questions(n, lang)}})


def kids_corner_en(request):
    """English kids corner: the English «Surah X for kids» articles, 3 questions each, stars and a certificate"""
    from . import kids_stories as ks
    stories = ks.stories('en')
    return render(request, 'en/kids_corner.html', {
        'stories': stories, 'max_stars': ks.max_stars('en'), 'cert_stars': ks.STARS_FOR_CERTIFICATE,
        'quiz_data': {s['id']: s['quiz'] for s in stories}})


def tasmee_en(request):
    """نفس أداة التسميع بواجهة إنجليزي (التعرف على الكلام عربي برضه)"""
    from core.en_content import SURAH_EN
    idx = quran.index()
    return render(request, 'en/tasmee.html', {
        'tm_index': [[s['id'], tr, s['count']] for s, (tr, _) in zip(idx, SURAH_EN)],
        'popular': [(n, SURAH_EN[n - 1][0]) for n in (1, 67, 18, 36, 55, 56, 78, 87, 112)],
    })


def juz_amma_challenge(request):
    import copy
    from .challenge import RAMADAN_START, plan
    kids = quran.kids_articles()
    days = copy.deepcopy(plan())
    for d in days:
        for it in d['items']:
            hit = kids.get(it['surah'])
            it['kids_url'] = hit[0] if hit and it['from'] == 1 else ''
    return render(request, 'learning/challenge.html', {'days': days, 'total_ayat': sum(d['ayat'] for d in days),
                                                       'ramadan_start': RAMADAN_START,
                                                       'ALT_URL': '/en/quran/juz-amma-challenge/'})


def certificate(request):
    idx = quran.index()
    return render(request, 'learning/certificate.html', {
        'surahs': [(i + 1, s['name']) for i, s in enumerate(idx)],
        'pre_surah': request.GET.get('surah', ''), 'pre_name': (request.GET.get('name') or '')[:40],
        'ALT_URL': '/en/quran/certificate/',
    })


def ramadan(request):
    from .planner import KHATMA_PRESETS  # noqa: F401  (الروابط للخطط الجاهزة)
    from blog.models import Post
    live = set(Post.objects.indexable().filter(slug__regex=r'^juz-[0-9]+-themes-and-summary$').values_list('slug', flat=True))
    juz = [(n, f'/blog/juz-{n}-themes-and-summary/' if f'juz-{n}-themes-and-summary' in live else '') for n in range(1, 31)]
    return render(request, 'learning/ramadan.html', {'ALT_URL': '/en/ramadan/', 'juz': juz,
                                                     'juz_live': sum(1 for _, u in juz if u)})
