"""مسابقة رمضان القرآنية: صفحة المسابقة والتسجيل (بتتفهرس)، وصفحة المتسابق برابط سري (noindex)."""
import re

from django.db import IntegrityError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import questions
from .models import CERT_DAYS, READING, RAMADAN_1448, Competition, Entry, Participant

COOKIE = 'rc_token'
SALT = 'contest'
SLUG = 'ramadan-1448'


def competition():
    comp, _ = Competition.objects.get_or_create(slug=SLUG, defaults={
        'title': 'مسابقة رمضان القرآنية 1448', 'start_date': RAMADAN_1448, 'days': 30})
    return comp


def _me(request, comp):
    token = request.get_signed_cookie(COOKIE, default=None, salt=SALT)
    return Participant.objects.filter(competition=comp, token=token).first() if token else None


def _login(response, request, p):
    response.set_signed_cookie(COOKIE, p.token, salt=SALT, max_age=150 * 86400, httponly=True, samesite='Lax',
                               secure=request.is_secure())
    return response


def boards(comp):
    qs = comp.participants.filter(points__gt=0).order_by('-points', 'created_at')
    return {'all': list(qs[:30]), 'kids': list(qs.filter(age_group='kids')[:20]), 'adults': list(qs.filter(age_group='adults')[:20])}


def _landing_ctx(request, comp, **extra):
    today = timezone.localdate()
    ctx = {'comp': comp, 'phase': comp.phase(), 'me': _me(request, comp),
           'days_left': max(0, (comp.start_date - today).days), 'today': comp.today_index(),
           'board': boards(comp) if comp.phase() != 'before' else None,
           'demo': questions.public(questions.day_questions(1, juz=30, prefix='demo'), with_answers=True),
           'prizes': [line.strip() for line in comp.prizes.splitlines() if line.strip()],
           'count': comp.participants.count(), 'form': {}, 'errors': {}, 'age_choices': Participant.AGE,
           'cert_days': CERT_DAYS}
    ctx.update(extra)
    return ctx


def landing(request):
    comp = competition()
    return render(request, 'contest/landing.html', _landing_ctx(request, comp))


@require_POST
def register(request):
    comp = competition()
    if not comp.registration_open or comp.phase() == 'after' or request.POST.get('website'):
        return redirect('ramadan_competition')
    p = request.POST
    form = {'name': (p.get('name') or '').strip()[:40], 'phone': (p.get('phone') or '').strip()[:25],
            'country': (p.get('country') or '').strip()[:60], 'gender': 'f' if p.get('gender') == 'f' else 'm',
            'age_group': 'kids' if p.get('age_group') == 'kids' else 'adults', 'contact_ok': bool(p.get('contact_ok'))}
    errors = {}
    if len(form['name']) < 2:
        errors['name'] = 'اكتب اسم المتسابق.'
    if len(re.sub(r'\D', '', form['phone'])) < 7:
        errors['phone'] = 'اكتب رقم واتساب صحيح بكود الدولة.'
    if errors:
        return render(request, 'contest/landing.html', _landing_ctx(request, comp, form=form, errors=errors))
    me = (Participant.objects.filter(competition=comp, phone=form['phone'], name=form['name']).first()
          or Participant.objects.create(competition=comp, **form))
    return _login(redirect('contest_me'), request, me)


def magic(request, token):
    """رابط المتسابق السري: بيفتح صفحته من أي جهاز"""
    comp = competition()
    me = get_object_or_404(Participant, competition=comp, token=token)
    return _login(redirect('contest_me'), request, me)


def me(request):
    comp = competition()
    p = _me(request, comp)
    if not p:
        return redirect(reverse('ramadan_competition') + '#register')
    phase, today = comp.phase(), comp.today_index()
    done = {e.day: e for e in p.entries.all()}
    cards = []
    for d in (comp.open_days() if phase == 'running' else []):
        qs = questions.day_questions(d)
        cards.append({'day': d, 'juz': min(d, 30), 'entry': done.get(d), 'questions': questions.public(qs, with_answers=d in done)})
    group_rank = comp.participants.filter(age_group=p.age_group, points__gt=p.points).count() + 1
    resp = render(request, 'contest/me.html', {
        'comp': comp, 'phase': phase, 'p': p, 'cards': cards, 'reading': READING,
        'rank': p.rank() if p.points else None, 'group_rank': group_rank if p.points else None,
        'streak': p.streak(today), 'history': [done[d] for d in sorted(done)],
        'days_left': max(0, (comp.start_date - timezone.localdate()).days),
        'link': request.build_absolute_uri(reverse('contest_magic', args=[p.token])),
        'cert_ok': phase == 'after' and _eligible(comp, p)})
    resp['Cache-Control'] = 'private, no-store'
    return resp


@require_POST
def submit(request):
    comp = competition()
    p = _me(request, comp)
    if not p:
        return redirect('ramadan_competition')
    try:
        day = int(request.POST.get('day', 0))
    except ValueError:
        day = 0
    if day not in comp.open_days() or Entry.objects.filter(participant=p, day=day).exists():
        return redirect('contest_me')
    reading = request.POST.get('reading')
    entry = Entry(participant=p, day=day, reading=reading if reading in dict(READING) else 'none',
                  quiz_right=questions.grade(day, [request.POST.get(f'a{i}', '') for i in range(3)]),
                  tasmee=bool(request.POST.get('tasmee')))
    entry.compute_points()
    try:
        entry.save()
    except IntegrityError:
        pass
    p.refresh_totals()
    return redirect(reverse('contest_me') + f'#day-{day}')


def _eligible(comp, p):
    if p.days_active >= CERT_DAYS:
        return True
    return bool(p.points) and comp.participants.filter(age_group=p.age_group, points__gt=p.points).count() < 3


def certificate(request, token):
    comp = competition()
    p = get_object_or_404(Participant, competition=comp, token=token)
    if comp.phase() != 'after' or not _eligible(comp, p):
        raise Http404
    place = comp.participants.filter(age_group=p.age_group, points__gt=p.points).count() + 1 if p.points else None
    return render(request, 'contest/certificate.html', {'comp': comp, 'p': p, 'place': place if place and place <= 3 else None})
