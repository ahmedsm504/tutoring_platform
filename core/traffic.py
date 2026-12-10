"""عدد مشاهدات المقالات والأسئلة.

- is_bot(): الزحافات (جوجل وبينج وأدوات القياس) مابتتحسبش مشاهدة، عشان الرقم يبقى زوار حقيقيين.
- صفحة /admin/traffic/: إجمالي المشاهدات والأكتر مشاهدة من المقالات والأسئلة والتصنيفات.
"""
import re

from django.contrib.admin.views.decorators import staff_member_required
from django.core.cache import cache
from django.db.models import Count, F, Sum
from django.http import HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

BOT_RE = re.compile(
    r'bot|crawl|spider|slurp|bingpreview|mediapartners|adsbot|lighthouse|pagespeed|headlesschrome|'
    r'python-requests|curl/|wget|httpx|go-http-client|okhttp|facebookexternalhit|whatsapp|telegram|'
    r'preview|monitor|uptime|scrapy|feedfetcher|google-inspectiontool|chrome-lighthouse', re.I)


def is_bot(request):
    ua = request.META.get('HTTP_USER_AGENT', '')
    return not ua or bool(BOT_RE.search(ua))


@staff_member_required
def traffic(request):
    from blog.models import Category, Post
    from qna.models import PublicQuestion
    posts = Post.objects.filter(status='published')
    questions = PublicQuestion.objects.filter(status='approved')
    post_views = posts.aggregate(n=Sum('views_count'))['n'] or 0
    q_views = questions.aggregate(n=Sum('view_count'))['n'] or 0
    n_posts, n_q = posts.count(), questions.count()
    cats = (Category.objects.filter(posts__status='published')
            .annotate(views=Sum('posts__views_count'), n=Count('posts')).order_by('-views')[:15])
    return render(request, 'admin/traffic.html', {
        'title': 'عدد المشاهدات: المقالات والأسئلة',
        'post_views': post_views, 'q_views': q_views, 'total': post_views + q_views,
        'n_posts': n_posts, 'n_q': n_q,
        'avg_post': round(post_views / n_posts) if n_posts else 0,
        'avg_q': round(q_views / n_q) if n_q else 0,
        'top_posts': posts.only('title', 'slug', 'views_count', 'published_at').order_by('-views_count')[:30],
        'top_questions': questions.only('title', 'slug', 'view_count', 'created_at').order_by('-view_count')[:30],
        'cats': cats,
        'zero_posts': posts.filter(views_count=0).count(),
    })


@csrf_exempt
@require_POST
def hit(request, kind, pk):
    """مشاهدة واحدة من المتصفح (navigator.sendBeacon بعد ما الصفحة تفتح). الزحافات مابتتحسبش،
    ونفس الزائر (IP) مايتحسبش أكتر من مرة للصفحة نفسها في نص ساعة."""
    if is_bot(request):
        return HttpResponse(status=204)
    from core.geo import client_ip
    if not cache.add(f'hit:{kind}:{pk}:{client_ip(request)}', 1, 1800):
        return HttpResponse(status=204)
    if kind == 'p':
        from blog.models import Post
        Post.objects.filter(pk=pk, status='published').update(views_count=F('views_count') + 1)
    elif kind == 'q':
        from qna.models import PublicQuestion
        PublicQuestion.objects.filter(pk=pk, status='approved').update(view_count=F('view_count') + 1)
    return HttpResponse(status=204)


@never_cache
def csrf_token_view(request):
    """توكن CSRF للفورمز في الصفحات المتخزنة في الكاش (static/js/csrf.js بيجيبه أول ما الزائر يبدأ يكتب)"""
    return JsonResponse({'token': get_token(request)})
