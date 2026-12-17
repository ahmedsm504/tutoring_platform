import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings
from django.http import Http404, HttpResponsePermanentRedirect
from django.urls import reverse
from django.utils.encoding import iri_to_uri
from django.shortcuts import render, get_object_or_404, redirect
from .reading_practice import PRACTICE
from django.db.models import Q, Count, Sum
from django.core.paginator import Paginator
from django.contrib import messages
from .models import Post, Category, Comment, PostVideo

def _indexable_categories():
    """التصنيفات اللي فيها مقالات مفهرسة، مع عددها"""
    counts = {}
    for cid in Post.objects.indexable().values_list('category_id', flat=True):
        counts[cid] = counts.get(cid, 0) + 1
    cats = list(Category.objects.filter(pk__in=[c for c in counts if c]))
    for c in cats:
        c.posts_count = counts[c.pk]
    return cats


def blog_list(request):
    """عرض قائمة المقالات مع البحث والفلترة"""
    # القوائم العامة بتعرض المقالات الطويلة المفهرسة بس (انظر INDEX_MIN_CHARS)، والبحث بيدور في كل المنشور
    search_query = request.GET.get('search', '')
    base_qs = Post.objects.published() if search_query else Post.objects.indexable()
    posts_list = base_qs.select_related('author', 'category')
    
    # البحث
    if search_query:
        posts_list = posts_list.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(excerpt__icontains=search_query)
        )
    
    # الفلترة حسب التصنيف
    category_slug = request.GET.get('category', '')
    if category_slug:
        posts_list = posts_list.filter(category__slug=category_slug)
    
    # الترتيب
    sort_by = request.GET.get('sort', 'latest')
    if sort_by == 'popular':
        posts_list = posts_list.order_by('-views_count')
    elif sort_by == 'oldest':
        posts_list = posts_list.order_by('created_at')
    else:  # latest
        posts_list = posts_list.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(posts_list, 9)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)
    
    # المقالات المميزة
    featured_posts = Post.objects.indexable().filter(is_featured=True)[:3]
    
    # التصنيفات مع عدد المقالات
    categories = _indexable_categories()
    
    # المقالات الأكثر قراءة
    popular_posts = Post.objects.indexable().order_by('-views_count')[:5]
    

    # ✅ جديد: أحدث الفيديوهات من كل المقالات المنشورة (لعرضها في الشريط الجانبي)
    recent_videos = PostVideo.objects.filter(
        post__status='published'
    ).select_related('post').order_by('-id')[:4]

    # عدادات المدونة (كل المنشور، مش المفلتر)
    total_posts = Post.objects.indexable().count()
    from .word_guides import library, matching_guides
    term = search_query.strip()
    guides = (matching_guides(term) if posts.number == 1 and not category_slug
              and 2 <= len(term) <= 60 else [])
    try:
        from qna.models import PublicQuestion
        from qna.views import question_redirects
        total_questions = PublicQuestion.objects.filter(
            status='approved', official_answer__isnull=False,
        ).exclude(slug__in=question_redirects()).count()
    except Exception:
        total_questions = 0

    context = {
        'total_posts': total_posts,
        'guide_count': len(library()[0]) if posts.number == 1 and not search_query else 0,
        'guide_matches': guides[:4],
        'more_guides': len(guides) > 4,
        'total_questions': total_questions,
        'posts': posts,
        'featured_posts': featured_posts,
        'categories': categories,
        'popular_posts': popular_posts,
        'search_query': search_query,
        'current_category': category_slug,
        'current_sort': sort_by,
        'recent_videos': recent_videos,
        'total_views': Post.objects.indexable().aggregate(total=Sum('views_count'))['total'] or 0,
    }
    
    return render(request, 'blog/blog_list.html', context)


def _surah_link(post):
    from learning.quran import surah_from_title
    return surah_from_title(post.title)


def _listen_surah(post):
    """السورة اللي المقال عنها (للمشغل الصوتي): من العنوان العربي، أو للمقال الإنجليزي من المقال العربي المقابل"""
    r = _surah_link(post)
    if r:
        return r
    try:
        from content_seed import translation_pairs
        other = translation_pairs().get(post.slug)
    except Exception:
        other = None
    if other:
        title = Post.objects.filter(slug=other, status='published').values_list('title', flat=True).first()
        if title:
            return _surah_link(Post(title=title))
    return None


def _section_surahs(post, limit=8):
    """الصفحات الشاملة (مقالات مدموجة): السور اللي أقسامها بتتكلم عنها -> [(رقم، اسم)]"""
    if _surah_link(post):
        return []
    from core.templatetags.content_tags import toc
    from learning.quran import surah_from_title
    out = []
    for _, heading in toc(post.content):
        s = surah_from_title(heading)
        if s and s not in out:
            out.append(s)
    return out[:limit]


@lru_cache(maxsize=1)
def merged_redirects():
    """{slug قديم: 'slug_الصفحة_الشاملة#القسم'} للمقالات القصيرة اللي اتدمجت"""
    path = Path(settings.BASE_DIR) / 'content_seed' / 'merged_redirects.json'
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return {}


# slugs قديمة اتغيرت -> الـ slug الصحيح
RETIRED_GUIDES = {
    'saudi-school-quran-routine': 'teaching-quran-to-kids',
    'siblings-quran-lessons': 'teaching-quran-to-siblings',
    'quran-parent-progress-note': 'quran-hifz-by-age-kids',
    'shy-child-online-recitation': 'child-fear-of-mistakes-quran',
    'quran-homework-after-absence': 'recovering-forgotten-hifz',
    'quran-shift-work-plan': 'hifz-for-shift-workers',
    'exam-week-quran-review': 'hifz-with-thanaweya-amma',
    'hifz-page-boundaries': 'hifz-linking-passages',
    'hifz-partner-protocol': 'how-to-memorize-quran-plan',
    'hifz-quarter-check': 'memorizing-juz-and-hizb-starts',
    'madd-wasl-waqf-practice': 'madd-types-tajweed',
    'madd-alif-ya-waw-lab': 'madd-types-tajweed',
    'tajweed-noon-four-cards': 'noon-sakinah-tanween-rules',
    'qalqalah-stop-drill': 'qalqalah-rules',
    'tajweed-mim-shafawi-lab': 'meem-sakinah-rules',
    'online-quran-sound-check': 'free-trial-quran-class-guide',
    'online-quran-lesson-comparison': 'free-trial-quran-class-guide',
    'saudi-online-quran-time-confirmation': 'free-trial-quran-class-guide',
    'quran-teen-self-review': 'teen-quran-hifz-motivation',
    'quran-first-reading-or-hifz': 'best-age-to-start-hifz',
}

SLUG_ALIASES = {
    **RETIRED_GUIDES,
    'allah-name-al-awwal-al-akhir-az-zahir-al-batin-meaning': 'allah-names-al-awwal-al-akhir-meaning',
}


def article_amp(request, slug):
    from core.templatetags.content_tags import is_latin
    if slug in RETIRED_GUIDES and not Post.objects.published().filter(slug=slug).exists():
        return redirect('article_amp', slug=RETIRED_GUIDES[slug], permanent=True)
    post = get_object_or_404(Post, slug=slug, status='published')
    if not post.is_indexable:
        return redirect('blog_detail', slug=slug)
    return render(request, 'blog/article_amp.html', {
        'post': post, 'en': is_latin(post.title), 'practice': PRACTICE.get(post.slug),
        'original': settings.CANONICAL_URL.rstrip('/') + reverse('blog_detail', args=[slug]),
    })


def blog_detail(request, slug):
    """عرض تفاصيل مقال واحد"""
    post = Post.objects.filter(slug=slug, status='published').first()
    if post is None:
        alias = SLUG_ALIASES.get(slug)
        if alias and alias not in merged_redirects():
            return redirect('blog_detail', slug=alias, permanent=True)
        # مقالات قصيرة اتدمجت في صفحة شاملة -> 301 للقسم بتاعها جوه الصفحة
        merged = merged_redirects().get(alias or slug)
        if merged:
            target, _, anchor = merged.partition('#')
            url = reverse('blog_detail', args=[target]) + (f'#{anchor}' if anchor else '')
            return HttpResponsePermanentRedirect(iri_to_uri(url))
        # لينكات قديمة أو مقطوعة (زي /blog/waqf-and-ibtid/) -> لو في مقال واحد بيبدأ بنفس الكلام نحوّل عليه
        if len(slug) >= 8:
            matches = list(Post.objects.filter(slug__startswith=slug, status='published').values_list('slug', flat=True)[:2])
            if len(matches) == 1:
                return redirect('blog_detail', slug=matches[0], permanent=True)
        raise Http404
    
    # عدد المشاهدات بيتسجل من المتصفح بعد ما الصفحة تفتح (/hit/p/<id>/ في core/traffic.py)،
    # عشان الصفحة تتخزن في كاش Cloudflare والعدّ يفضل شغال، والزحافات اللي مابتشغّلش JS مابتتحسبش
    
    # التعليقات المعتمدة فقط
    comments = post.comments.filter(is_approved=True).order_by('-created_at')
    
    # مقالات ذات صلة (من نفس التصنيف)
    from .related import related_posts as _related, prev_next, discover_posts
    related_posts = _related(post, limit=4)
    new_posts = discover_posts(post, exclude=[p.pk for p in related_posts])
    prev_post, next_post = prev_next(post)
    from core.crosslinks import questions_for_post
    post_questions = questions_for_post(post)

    # ✅ جديد: معرض الصور وفيديوهات المقال
    gallery_images = post.gallery_images.all()
    videos = post.videos.all()
    
    # معالجة إرسال التعليق
    if request.method == 'POST' and post.allow_comments:
        author_name = request.POST.get('author_name', '').strip()
        author_email = request.POST.get('author_email', '').strip()
        content = request.POST.get('content', '').strip()
        
        if author_name and author_email and content:
            Comment.objects.create(
                post=post,
                author_name=author_name,
                author_email=author_email,
                content=content
            )
            messages.success(request, 'Thank you! Your comment will appear after review.' if post.title.isascii() or post.title[:1].isascii() else 'تم إرسال تعليقك بنجاح! سيتم عرضه بعد الموافقة عليه.')
            return redirect('blog_detail', slug=slug)
        else:
            messages.error(request, 'Please fill in all fields.' if post.title[:1].isascii() else 'الرجاء ملء جميع الحقول!')
    
    context = {
        'post': post,
        'comments': comments,
        'comments_count': comments.count(),
        'related_posts': related_posts,
        'post_questions': post_questions,
        'new_posts': new_posts,
        'quran_surah': _listen_surah(post),
        'quran_surahs': _section_surahs(post),
        'prev_post': prev_post,
        'next_post': next_post,
        'gallery_images': gallery_images,
        'videos': videos,
        'indexable': post.is_indexable,
        'shows_ads': post.shows_ads,
    }
    
    from django.template.loader import render_to_string
    from core.templatetags.content_tags import is_latin
    from .cta import for_post as cta_for_post
    context['practice'] = PRACTICE.get(post.slug)
    context['cta'] = cta_for_post(post, en=is_latin(post.title))
    context['mid_cta_html'] = render_to_string('blog/_mid_cta.html', {'en': is_latin(post.title), 'cta': context['cta']}, request=request)
    # حكايات الأطفال: صندوق «أجب واكسب النجوم» في آخر المقال (نفس أسئلة ركن الأطفال /kids/)
    from learning import kids_stories
    _kl = 'en' if is_latin(post.title) else 'ar'
    # كل اللي عندنا عن السورة (ورقة عمل، طريقة حفظها، أسئلتها، ألعابها) تحت المقالات اللي عن سورة
    if _kl == 'ar' and context.get('quran_surah'):
        from learning.links import surah_links
        context['surah_links'] = surah_links(context['quran_surah'][0],
                                             exclude=('mushaf', 'kids') if post.slug.endswith('-for-kids') else ('mushaf',))
    context['kids_stories'] = kids_stories.for_article(post.slug, _kl)
    if context['kids_stories']:
        context.update(kids_quiz={s['id']: s['quiz'] for s in context['kids_stories']},
                       kids_cert_stars=kids_stories.STARS_FOR_CERTIFICATE, kids_max_stars=kids_stories.max_stars(_kl))
    # المقال الإنجليزي بيتعرض بهيدر وفوتر إنجليزي (LTR)، وزرار اللغة بيودّي لترجمته لو موجودة
    from core.templatetags.content_tags import translation_of
    _alt = translation_of(post.slug)
    if is_latin(post.title):
        context['LANG'] = 'en'
        context['ALT_URL'] = f'/blog/{_alt}/' if _alt else '/'
    else:
        context['ALT_URL'] = f'/blog/{_alt}/' if _alt else '/en/'
    response = render(request, 'blog/blog_detail.html', context)
    if request.method == 'GET' and not request.user.is_authenticated:
        from django.utils.http import http_date
        changed = post.updated_at or post.published_at
        if changed:
            response['Last-Modified'] = http_date(changed.timestamp())
    return response


def category_posts(request, slug):
    """عرض مقالات تصنيف معين"""
    category = get_object_or_404(Category, slug=slug)
    posts_list = Post.objects.indexable().filter(
        category=category
    ).select_related('category').order_by('-created_at')
    
    # Pagination
    paginator = Paginator(posts_list, 9)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    # الشريط الجانبي (نفس بيانات صفحة المدونة)
    categories = _indexable_categories()
    popular_posts = Post.objects.indexable().order_by('-views_count')[:5]
    
    context = {
        'category': category,
        'posts': posts,
        'categories': categories,
        'popular_posts': popular_posts,
    }
    
    return render(request, 'blog/category_posts.html', context)
