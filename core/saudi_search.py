"""Read-only Search Console breakdown. Never replace the global GSC dataset."""
from datetime import timedelta
from urllib.parse import quote, unquote, urlsplit

from django.core.cache import cache

from . import gsc


def _fetch(client, start, end, dimension):
    response = client.post(
        f'https://www.googleapis.com/webmasters/v3/sites/{quote(gsc.SITE, safe="")}/searchAnalytics/query',
        json={
            'startDate': start.isoformat(), 'endDate': end.isoformat(),
            'dimensions': [dimension], 'type': 'web', 'dataState': 'final',
            'dimensionFilterGroups': [{'filters': [
                {'dimension': 'country', 'operator': 'equals', 'expression': 'sau'}
            ]}], 'rowLimit': 56 if dimension == 'date' else 1000,
        }, timeout=5,
    )
    response.raise_for_status()
    return response.json().get('rows', [])


def _metrics(rows):
    impressions = sum(row['impressions'] for row in rows)
    clicks = sum(row['clicks'] for row in rows)
    return {
        'clicks': int(clicks), 'impressions': int(impressions),
        'ctr': round(100 * clicks / impressions, 2) if impressions else None,
        'position': round(sum(row['position'] * row['impressions'] for row in rows) / impressions, 1)
        if impressions else None,
    }


def report():
    # Search Console dates are inclusive and use Pacific time.
    start, end = gsc.performance_period()
    previous = start - timedelta(days=28)
    key = f'sa-search:v2:{gsc.SITE}:{end}'
    saved = cache.get(key)
    if saved is not None:
        return saved
    with gsc.session() as client:
        daily = _fetch(client, previous, end, 'date')
        periods = []
        for first, last in [(start, end), (previous, start - timedelta(days=1))]:
            rows = [r for r in daily if str(first) <= r['keys'][0] <= str(last)]
            periods.append({'label': f'{first} – {last}', 'days': len(rows), **_metrics(rows)})
        tables = [('الفترة', periods)]
        opportunities = []
        for dim, label in [('page', 'الصفحة'), ('query', 'عبارة البحث')]:
            rows = []
            for entry in _fetch(client, start, end, dim):
                value = entry['keys'][0]
                if dim == 'page':
                    value = unquote(urlsplit(value).path)
                rows.append({'label': value, **_metrics([entry])})
            tables.append((label, rows[:25]))
            candidates = [row for row in rows if row['impressions'] >= 50 and
                          4 <= row['position'] <= 15 and row['ctr'] < 1.5]
            opportunities.append((label, sorted(candidates, key=lambda row: -row['impressions'])[:25]))
        tables.extend(opportunities)
    cache.set(key, tables, 3600)
    return tables
