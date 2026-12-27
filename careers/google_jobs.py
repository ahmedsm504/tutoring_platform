"""إبلاغ جوجل بصفحات الوظائف أول بأول (Google Indexing API).

جوجل بيسمح باستخدام Indexing API لصفحات الوظائف (اللي فيها JobPosting) بالذات: الوظيفة الجديدة أو المتعدلة بتتزحف
خلال ساعات وتظهر في بحث جوجل وجوجل للوظائف، والوظيفة اللي اتقفلت بتتشال. بيشتغل لوحده مع كل نشر (Procfile) ومع
مهمة Search Console اليومية، فأي تعديل من الأدمن بيوصل جوجل خلال يوم.

الشروط: نفس مفتاح الـ service account بتاع Search Console (وهو Owner في الموقع)، و«Web Search Indexing API» مفعّل
في مشروع Google Cloud بتاعه. لو مش مفعّل، رسالة جوجل بتتسجل في عمود «جوجل» في قائمة الوظائف في الأدمن.
"""
import os

from django.conf import settings
from django.utils import timezone

ENDPOINT = 'https://indexing.googleapis.com/v3/urlNotifications:publish'
SCOPE = 'https://www.googleapis.com/auth/indexing'


class NotConfigured(Exception):
    pass


def _session():
    from accounts.notifications import ENV_NAMES, _parse_key
    raw = os.environ.get('GSC_CREDENTIALS_JSON') or next(
        (os.environ.get(k) for k in ENV_NAMES if os.environ.get(k)), None)
    if not raw:
        raise NotConfigured('مفيش مفتاح service account')
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2 import service_account
    return AuthorizedSession(service_account.Credentials.from_service_account_info(_parse_key(raw), scopes=[SCOPE]))


def _url(job):
    return getattr(settings, 'CANONICAL_URL', 'https://alagme.com').rstrip('/') + job.get_absolute_url()


def notify(session, url, deleted=False):
    """(نجح؟، ملاحظة قصيرة)"""
    try:
        r = session.post(ENDPOINT, json={'url': url, 'type': 'URL_DELETED' if deleted else 'URL_UPDATED'}, timeout=20)
    except Exception as e:
        return False, f'تعذر الاتصال: {e}'[:200]
    if r.status_code == 200:
        return True, ''
    try:
        msg = r.json().get('error', {}).get('message', '')
    except ValueError:
        msg = r.text
    return False, f'{r.status_code}: {msg}'[:200]


def sync(write=print, session=None):
    """يبلّغ جوجل بكل وظيفة مفتوحة جديدة أو اتعدلت بعد آخر إبلاغ، وبكل وظيفة اتقفلت."""
    from .models import JobOpening
    pending = []
    for job in JobOpening.objects.all():
        if job.is_active and (not job.google_indexed_at or job.updated_at > job.google_indexed_at):
            pending.append((job, False))
        elif not job.is_active and job.google_indexed_at:
            pending.append((job, True))
    if not pending:
        return 0
    try:
        session = session or _session()
    except NotConfigured as e:
        write(f'Google Jobs: تخطّي ({e})')
        return 0
    done = 0
    for job, deleted in pending:
        ok, note = notify(session, _url(job), deleted)
        now = timezone.now()
        if ok:
            done += 1
            job.google_indexed_at = None if deleted else now
            job.google_index_note = (f'اتشالت من جوجل {now:%Y-%m-%d}' if deleted else f'اتبلّغ جوجل {now:%Y-%m-%d}')
        else:
            job.google_index_note = note
        JobOpening.objects.filter(pk=job.pk).update(google_indexed_at=job.google_indexed_at,
                                                    google_index_note=job.google_index_note)
        write(f"Google Jobs: {'✅' if ok else '⚠️'} {_url(job)} {note}")
        if not ok and note.startswith('403'):
            break  # الـ API مش مفعّل أو مفيش صلاحية: نفس الرد لكل الروابط
    return done
