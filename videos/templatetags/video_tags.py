"""فيديو يشرح الصفحة: لو فيه فيديو منشور «رابط الصفحة» بتاعه (page_url) هو الصفحة الحالية، بيظهر كارت
صغير آخر الصفحة يودّي لصفحة الفيديو. أي فيديو جديد يتربط بأي صفحة من الأدمن من غير كود."""
from django import template
from django.core.cache import cache

register = template.Library()
CACHE_KEY = 'videos:page_urls:v1'


def page_videos():
    data = cache.get(CACHE_KEY)
    if data is None:
        from videos.models import Video
        data = {}
        for v in Video.objects.filter(is_published=True).exclude(page_url='').order_by('-published_at'):
            data.setdefault(v.page_url, {'url': v.get_absolute_url(), 'title': v.title,
                                         'thumb': v.thumbnail_url, 'short': v.is_short})
        cache.set(CACHE_KEY, data, 600)
    return data


@register.inclusion_tag('videos/_page_video.html', takes_context=True)
def page_video(context):
    request = context.get('request')
    v = page_videos().get(request.path) if request is not None else None
    return {'pv': v}
