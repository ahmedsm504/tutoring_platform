import logging
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.http import HttpResponse
from django.urls import include, path
from django.views.decorators.cache import cache_page
from django.views.generic import RedirectView, TemplateView

from accounts import views as accounts_views
from core.push_status import push_status
from core.seo_opportunities import seo_opportunities
from core.traffic import csrf_token_view, hit, traffic

from .robots_view import llms_txt, robots_txt
from .sitemaps import (WordGuideSitemap, CoursesSitemap, KidsExtrasSitemap, BlogCategorySitemap, BlogPostSitemap, QNACategorySitemap, QNAIndexableQuestionsSitemap, CountrySitemap,
                       AyahSitemap, EnQuranSitemap, MushafPagesSitemap, QuranTopicsSitemap, QuranTajweedSitemap, JobSitemap, PlannerSitemap, QuranSitemap, StaticViewSitemap, VideoSitemap)


def indexnow_key(request):
    # ملف التحقق لازم محتواه يكون نفس المفتاح بالظبط (قبل كده كان بيرجع مفتاح تاني فـ IndexNow كان بيرفض)
    return HttpResponse(settings.INDEXNOW_KEY, content_type="text/plain")


sitemaps = {
    'static': StaticViewSitemap,
    'countries': CountrySitemap,
    'courses': CoursesSitemap,
    'kids': KidsExtrasSitemap,
    'blog': BlogPostSitemap,
    'word-guides': WordGuideSitemap,
    'blog-categories': BlogCategorySitemap,
    # الأسئلة المُجابة بس (السؤال من غير إجابة عليه noindex)
    # الأسئلة الفردية برا السايت ماب (إجاباتها قصيرة، noindex)؛ بتتفهرس جوه صفحات التجميع تحت
    'question-categories': QNACategorySitemap,
    'questions': QNAIndexableQuestionsSitemap,
    'quran': QuranSitemap,
    'ayat': AyahSitemap,
    'en-quran': EnQuranSitemap,
    'quran-topics': QuranTopicsSitemap,
    'quran-tajweed': QuranTajweedSitemap,
    'mushaf-pages': MushafPagesSitemap,
    'quran-tools': PlannerSitemap,
    'jobs': JobSitemap,
    'videos': VideoSitemap,
}


@cache_page(60 * 30)
def sitemap_view(request, **kwargs):
    if kwargs.get('section') and kwargs['section'] not in sitemaps:
        from django.http import Http404
        raise Http404
    # قالب بيضيف صورة الغلاف لكل مقال (image sitemap) عشان الصور تظهر في بحث جوجل للصور.
    # لو أي عنصر (مقال قديم مثلًا) عمل خطأ، بنسجله ونرجع الخريطة العادية بدل ما جوجل ياخد 500.
    try:
        resp = sitemap(request, sitemaps=sitemaps, template_name='sitemaps/sitemap_images.xml', **kwargs)
        resp.render()
        return resp
    except Exception:
        logging.getLogger(__name__).exception('sitemap_images فشل - هنرجع الخريطة بدون صور')
    safe = {}
    for name, cls in sitemaps.items():
        sm = cls()
        try:
            sm.get_urls(site=None, protocol='https')
            safe[name] = cls
        except Exception:
            logging.getLogger(__name__).exception('قسم %s في خريطة الموقع فيه خطأ واتشال مؤقتًا', name)
    resp = sitemap(request, sitemaps=safe, **({} if kwargs.get('section') not in safe else kwargs))
    resp.render()
    return resp


@cache_page(60 * 30)
def sitemap_index_view(request):
    """فهرس خرايط الموقع: خريطة لكل قسم (الآيات، القرآن الإنجليزي، المقالات...) عشان Search Console
    يوضح المفهرس في كل قسم لوحده. /sitemap.xml نفسها لسه فيها كل الروابط زي ما هي."""
    from django.contrib.sitemaps.views import index
    resp = index(request, sitemaps=sitemaps, sitemap_url_name='sitemap_section')
    resp.render()
    return resp


def ads_txt(request):
    # مطلوب لـ Google AdSense - من غيره جوجل بيقلل الإعلانات/الأرباح
    from django.conf import settings
    pub = settings.ADSENSE_CLIENT.replace('ca-', '')
    return HttpResponse(f'google.com, {pub}, DIRECT, f08c47fec0942fa0\n', content_type='text/plain')


urlpatterns = [
    path('ads.txt', ads_txt),
    path('admin/push-status/', push_status, name='push_status'),
    path('admin/seo-opportunities/', seo_opportunities, name='seo_opportunities'),
    path('admin/traffic/', traffic, name='admin_traffic'),
    path('hit/<str:kind>/<int:pk>/', hit, name='hit'),
    path('csrf/', csrf_token_view, name='csrf_token'),
    path('admin/', admin.site.urls),
    path('sitemap.xml', sitemap_view, name='django.contrib.sitemaps.views.sitemap'),
    path('sitemap-index.xml', sitemap_index_view, name='sitemap_index'),
    path('sitemap-<section>.xml', sitemap_view, name='sitemap_section'),
    path('robots.txt', robots_txt, name='robots'),
    path('llms.txt', llms_txt, name='llms_txt'),
    path(f'{settings.INDEXNOW_KEY}.txt', indexnow_key),
    path('favicon.ico', RedirectView.as_view(url=settings.STATIC_URL + 'images/favicon.ico', permanent=True)),

    # صفحة التواصل الأساسية بقت /contact/ - الرابط القديم بيتحول عليها (من غير صفحتين مكررتين)
    path('accounts/contact/', RedirectView.as_view(pattern_name='contact', permanent=True)),
    # رابط بحث قديم (/search?q=...) كان بيرجع 404 في Search Console: يروح للبحث في القرآن بنفس الكلمة
    path('search', RedirectView.as_view(url='/quran/search/', query_string=True, permanent=True)),
    path('search/', RedirectView.as_view(url='/quran/search/', query_string=True, permanent=True)),

    path('en/', include('core.urls_en')),
    path('fr/', include('core.urls_fr')),
    path('', include('core.urls')),
    path('', include('chat.urls')),
    path('', include('learning.urls')),
    path('accounts/', include('accounts.urls')),
    # Empty collection paths seen in incoming links. Keep missing detail slugs as 404.
    path('blog/category/', RedirectView.as_view(pattern_name='blog_list', permanent=True)),
    path('questions/question/', RedirectView.as_view(pattern_name='qna:question_list', permanent=True)),
    path('blog/', include('blog.urls')),
    path('qna/', RedirectView.as_view(url='/questions/', permanent=True)),  # رابط قديم في جوجل
    path('questions/', include('qna.urls', namespace='qna')),
    path('videos/', include('videos.urls')),
    path('', include('careers.urls')),
    path('', include('courses.urls')),
    path('', include('contest.urls')),
    path('', include('reminders.urls')),
    path('firebase-messaging-sw.js', TemplateView.as_view(
        template_name='firebase-messaging-sw.js', content_type='application/javascript'
    ), name='firebase-sw'),
    path('save-fcm-token/', accounts_views.save_fcm_token, name='save_fcm_token'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
