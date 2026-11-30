"""حالة كل رابط من روابط تقرير أداء جوجل على الموقع دلوقتي، ولقطات الأداء الأسبوعية.

جوجل بيبعت أداء آخر 28 يوم، فممكن يكون فيه روابط اتحولت أو اتقفلت من بعدها. من غير الحالة دي
أول جدول الفرص بيبقى مليان صفحات مابقتش موجودة."""
import re
from datetime import timedelta
from urllib.parse import unquote, urlparse

from django.utils import timezone

LIVE, REDIRECT, NOINDEX, MISSING = 'live', 'redirect', 'noindex', 'missing'


def page_status(url, _cache=None):
    from django.urls import Resolver404, resolve
    from blog.models import Post
    from blog.views import SLUG_ALIASES, merged_redirects
    from config.middleware import is_public_path
    from qna.views import question_redirects
    path = unquote(urlparse(url).path) or '/'
    if urlparse(url).query:
        return NOINDEX  # الروابط اللي فيها ? ممنوعة في robots.txt
    m = re.match(r'^/blog/([^/]+)/$', path)
    if m:
        slug = m.group(1)
        if slug in merged_redirects() or slug in SLUG_ALIASES:
            return REDIRECT
        post = Post.objects.filter(slug=slug).only('id', 'status', 'content').first()
        if not post:
            return REDIRECT if Post.objects.filter(slug__startswith=slug, status='published').count() == 1 else MISSING
        if post.status != 'published':
            return MISSING
        return LIVE if post.is_indexable else NOINDEX
    m = re.match(r'^/questions/question/([^/]+)/$', path)
    if m:
        if m.group(1) in question_redirects():
            return REDIRECT
        from qna.models import PublicQuestion
        q = PublicQuestion.objects.filter(slug=m.group(1)).select_related('official_answer').first()
        return LIVE if q and q.is_indexable else NOINDEX  # الإجابات القصيرة noindex
    if not is_public_path(path):
        return NOINDEX
    try:
        resolve(path)
    except Resolver404:
        return MISSING
    return LIVE


def refresh_statuses():
    from core.models import GscPagePerformance
    n = 0
    for p in GscPagePerformance.objects.only('id', 'url', 'page_status'):
        st = page_status(p.url)
        if st != p.page_status:
            GscPagePerformance.objects.filter(pk=p.pk).update(page_status=st)
            n += 1
    return n


def week_of(d):
    return d - timedelta(days=d.weekday())


def take_snapshot(today=None):
    """لقطة واحدة في الأسبوع (أول مرة يتسحب فيها الأداء في الأسبوع)"""
    from core.models import GscPagePerformance, GscPageSnapshot
    week = week_of(today or timezone.localdate())
    if GscPageSnapshot.objects.filter(week=week).exists():
        return 0
    rows = [GscPageSnapshot(url=p.url, week=week, clicks=p.clicks, impressions=p.impressions, ctr=p.ctr,
                            position=p.position) for p in GscPagePerformance.objects.all()]
    GscPageSnapshot.objects.bulk_create(rows, ignore_conflicts=True)
    return len(rows)


_BOOKINGS = {'at': None, 'data': {}}


def _path(u):
    return unquote(urlparse(u or '').path or '')


def bookings_by_path(days=90):
    """عدد الأشخاص (بالرقم) اللي حجزوا تجربة وأول صفحة دخلوها أو آخر صفحة قبل الحجز هي الصفحة دي.
    بيتحسب مرة كل 10 دقايق (الجدول بيعرضه لكل صف)."""
    from collections import defaultdict
    from accounts.models import TrialBooking
    now = timezone.now()
    if _BOOKINGS['at'] and now - _BOOKINGS['at'] < timedelta(minutes=10):
        return _BOOKINGS['data']
    people = defaultdict(set)
    qs = TrialBooking.objects.filter(is_complete=True, created_at__gte=now - timedelta(days=days))
    for phone, landing, prev in qs.values_list('phone', 'landing_page', 'from_page'):
        who = re.sub(r'\D', '', phone or '')[-9:] or phone
        for p in {_path(landing), _path(prev)} - {''}:
            people[p].add(who)
    _BOOKINGS.update(at=now, data={p: len(s) for p, s in people.items()})
    return _BOOKINGS['data']
