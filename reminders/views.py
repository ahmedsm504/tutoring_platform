import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Reminder


def _data(request):
    try:
        data = json.loads(request.body or b'{}')
    except ValueError:
        return None
    token, kind = str(data.get('token') or ''), data.get('kind')
    if not token or len(token) > 4096 or kind not in dict(Reminder.KINDS):
        return None
    return data, token, kind


def _int(v, lo, hi, default):
    try:
        return min(hi, max(lo, int(v)))
    except (TypeError, ValueError):
        return default


@csrf_exempt
@require_POST
def subscribe(request):
    parsed = _data(request)
    if not parsed:
        return JsonResponse({'ok': False}, status=400)
    data, token, kind = parsed
    from accounts.models import FCMToken
    FCMToken.objects.get_or_create(token=token)
    r, _ = Reminder.objects.update_or_create(token=token, kind=kind, defaults={
        'hour': _int(data.get('hour'), 0, 23, 20), 'tz_offset': _int(data.get('tz'), -840, 840, -120),
        'progress': _int(data.get('progress'), 0, 30, 0), 'active': True, 'expires': Reminder.default_expiry(kind),
        'lang': 'en' if data.get('lang') == 'en' else 'ar'})
    return JsonResponse({'ok': True, 'hour': r.hour, 'expires': r.expires.isoformat()})


@csrf_exempt
@require_POST
def unsubscribe(request):
    parsed = _data(request)
    if not parsed:
        return JsonResponse({'ok': False}, status=400)
    _, token, kind = parsed
    Reminder.objects.filter(token=token, kind=kind).update(active=False)
    return JsonResponse({'ok': True})


@csrf_exempt
@require_POST
def progress(request):
    """الكورس: آخر درس خلّصه الزائر (التقدم محفوظ على جهازه، فالجهاز هو اللي بيبلّغ)"""
    parsed = _data(request)
    if not parsed:
        return JsonResponse({'ok': False}, status=400)
    data, token, kind = parsed
    n = Reminder.objects.filter(token=token, kind=kind).update(progress=_int(data.get('progress'), 0, 30, 0))
    return JsonResponse({'ok': bool(n)})
