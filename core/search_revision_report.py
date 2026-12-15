"""First 28 complete Pacific days after the December snippet edits."""
from collections import Counter
from datetime import datetime, time, timedelta
from hashlib import sha256
import re
from urllib.parse import quote
from zoneinfo import ZoneInfo

from django.core.cache import cache

from accounts.models import TrialBooking
from blog.models import SearchRevision
from . import gsc
from .gsc_status import _path

PACIFIC = ZoneInfo('America/Los_Angeles')


def metrics(clicks, impressions, bookings):
    return dict(clicks=int(clicks), impressions=int(impressions), bookings=bookings,
                ctr=round(100 * clicks / impressions, 2) if impressions else None)


def period(client, slugs, start, end, sa):
    paths = ['/blog/' + slug + '/' for slug in slugs]
    pattern = '^https://alagme[.]com/blog/(' + '|'.join(map(re.escape, slugs)) + ')/$'
    filters = [{'dimension': 'page', 'operator': 'includingRegex', 'expression': pattern}]
    if sa:
        filters.append({'dimension': 'country', 'operator': 'equals', 'expression': 'sau'})
    response = client.post(
        f'https://www.googleapis.com/webmasters/v3/sites/{quote(gsc.SITE, safe="")}/searchAnalytics/query',
        json={'startDate': start.isoformat(), 'endDate': end.isoformat(), 'type': 'web',
              'dataState': 'final', 'dimensions': ['page'], 'rowLimit': 1000,
              'dimensionFilterGroups': [{'filters': filters}]}, timeout=10)
    response.raise_for_status()
    rows = {_path(r['keys'][0]): r for r in response.json().get('rows', [])}
    qs = TrialBooking.objects.filter(
        source='google', is_complete=True, landing_page__startswith='/blog/',
        created_at__gte=datetime.combine(start, time.min, PACIFIC),
        created_at__lt=datetime.combine(end + timedelta(days=1), time.min, PACIFIC))
    if sa:
        qs = qs.filter(country='السعودية')
    counts = Counter(_path(p) for p in qs.values_list('landing_page', flat=True))
    result = {}
    for path in paths:
        row = rows.get(path, {})
        result[path] = metrics(row.get('clicks', 0), row.get('impressions', 0), counts[path])
    total = metrics(*(sum(r[k] for r in result.values()) for k in ('clicks', 'impressions', 'bookings')))
    return {'start': start, 'end': end, 'total': total, 'pages': result}


def report(sa=False):
    revisions = list(SearchRevision.objects.filter(post__status='published').order_by('published_at').values(
        'published_at', 'post__slug', 'title', 'description'))
    if not revisions:
        return {}
    launch = revisions[0]['published_at'].astimezone(PACIFIC).date()
    cutoff = gsc.performance_period()[1]
    days = max(0, min(28, (cutoff - launch).days))
    slugs = [r['post__slug'] for r in revisions]
    digest = sha256('|'.join(slugs).encode()).hexdigest()
    key = f'snippets-v1:{sa}:{launch}:{cutoff}:{digest}'
    result = cache.get(key)
    if result is not None:
        return result
    result = {'days': days, 'launch': launch, 'count': len(slugs), 'sa': sa,
              'ready': launch + timedelta(days=31), 'revisions': revisions}
    if days:
        with gsc.session() as client:
            delta = timedelta(days=days)
            before = period(client, slugs, launch - delta, launch - timedelta(days=1), sa)
            after = period(client, slugs, launch + timedelta(days=1), launch + delta, sa)
        result['periods'] = [before, after]
        result['rows'] = [(r, before['pages']['/blog/' + r['post__slug'] + '/'], after['pages']['/blog/' + r['post__slug'] + '/'])
                          for r in revisions]
    cache.set(key, result, 3600)
    return result
