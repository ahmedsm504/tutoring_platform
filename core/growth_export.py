"""بيانات النمو (Search Console + الحجوزات) للمهام المجدولة اللي بتكتب المحتوى.

المهام بتشتغل في السحابة ومش بتقدر توصل للموقع، فالموقع هو اللي بيبعت البيانات:
بعد كل مزامنة GSC بيشفّرها بالمفتاح العام (config/growth_stats_pub.pem) ويحطها في فرع growth-data في الريبو
(stats.enc.json). الريبو public، بس الملف مشفّر، والمفتاح الخاص مع المهام بس (tools/content/growth_stats.py).
محتاج متغير بيئة GROWTH_GITHUB_TOKEN (fine-grained token: Contents read/write على الريبو ده بس). من غيره: مفيش حاجة بتحصل.
"""
import base64
import json
import logging
import os
from pathlib import Path

from django.conf import settings
from django.utils import timezone

REPO = 'ahmedsm504/tutoring_platform'
BRANCH = 'growth-data'
PATH = 'stats.enc.json'
log = logging.getLogger(__name__)


def build_stats(limit=1200):
    from core.gsc_status import bookings_by_path
    from core.models import GscPagePerformance, SerpTitleTest
    from urllib.parse import unquote, urlparse
    bookings = bookings_by_path()
    from core.models import SerpOverride
    # تجارب العناوين والأوصاف (أي صفحة): الصفحة اللي عليها تجربة شغالة ماتتعدلش لحد ما تخلص (عشان المقارنة
    # تفضل عادلة). «kept:YYYY-MM-DD» = آخر تغيير اتثبت وإمتى، عشان المهام تعرف تبني عليه وإمتى ينفع تجرب تاني.
    tests = {}
    for path, slug, status, decided in SerpTitleTest.objects.filter(
            status__in=(SerpTitleTest.ACTIVE, SerpTitleTest.KEPT)).order_by('started_at').values_list(
            'path', 'post__slug', 'status', 'decided_at'):
        key = path or (f'/blog/{slug}/' if slug else '')
        if key and tests.get(key) != SerpTitleTest.ACTIVE:
            tests[key] = status if status == SerpTitleTest.ACTIVE else f'kept:{decided.date() if decided else ""}'
    from blog.models import Post
    overrides = {o.path: o for o in SerpOverride.objects.all()}
    post_titles = {f'/blog/{slug}/': t for slug, t in Post.objects.exclude(serp_title='').values_list('slug', 'serp_title')}
    pages = []
    for p in GscPagePerformance.objects.order_by('-impressions')[:limit]:
        path = unquote(urlparse(p.url).path)
        o = overrides.get(path)
        pages.append({'path': path, 'impressions': p.impressions, 'clicks': p.clicks, 'ctr': p.ctr,
                      'position': p.position, 'status': p.page_status, 'queries': p.top_queries,
                      'bookings_90d': bookings.get(path, 0), 'title_test': tests.get(path, ''),
                      'serp_title': (o.title if o else '') or post_titles.get(path, ''),
                      'serp_description': o.description if o else ''})
    try:  # حالة إبلاغ جوجل بصفحات الوظائف (careers/google_jobs.py)
        from careers.models import JobOpening
        jobs = [{'path': j.get_absolute_url(), 'active': j.is_active, 'google': j.google_index_note,
                 'indexed_at': j.google_indexed_at.isoformat() if j.google_indexed_at else None}
                for j in JobOpening.objects.order_by('order', 'pk')]
    except Exception:
        jobs = []
    return {'generated_at': timezone.now().isoformat(), 'window_days': 28, 'pages': pages, 'google_jobs': jobs}


def encrypt(data):
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    pub = serialization.load_pem_public_key(
        (Path(settings.BASE_DIR) / 'config' / 'growth_stats_pub.pem').read_bytes())
    key, nonce = AESGCM.generate_key(bit_length=256), os.urandom(12)
    ct = AESGCM(key).encrypt(nonce, json.dumps(data, ensure_ascii=False).encode(), None)
    wrapped = pub.encrypt(key, padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    b = lambda x: base64.b64encode(x).decode()
    return {'v': 1, 'key': b(wrapped), 'nonce': b(nonce), 'data': b(ct)}


def export():
    token = os.environ.get('GROWTH_GITHUB_TOKEN')
    if not token:
        return False
    import requests
    api = f'https://api.github.com/repos/{REPO}'
    h = {'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json'}
    body = json.dumps(encrypt(build_stats())).encode()
    r = requests.get(f'{api}/contents/{PATH}', params={'ref': BRANCH}, headers=h, timeout=30)
    sha = r.json().get('sha') if r.status_code == 200 else None
    payload = {'message': 'growth stats', 'branch': BRANCH, 'content': base64.b64encode(body).decode()}
    if sha:
        payload['sha'] = sha
    r = requests.put(f'{api}/contents/{PATH}', json=payload, headers=h, timeout=30)
    r.raise_for_status()
    return True


def safe_export():
    try:
        return export()
    except Exception:
        log.exception('growth stats export فشل')
        return False
