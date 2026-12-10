"""عدد مشاهدات المقالات والأسئلة.

- is_bot(): الزحافات (جوجل وبينج وأدوات القياس) مابتتحسبش مشاهدة، عشان الرقم يبقى زوار حقيقيين.
- صفحة /admin/traffic/: إجمالي المشاهدات والأكتر مشاهدة من المقالات والأسئلة والتصنيفات.
"""
import re

from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Sum
from django.shortcuts import render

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
