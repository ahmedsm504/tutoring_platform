from django.core.paginator import Paginator
from django.db.models import F
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .models import Video


def video_list(request):
    qs = Video.objects.filter(is_published=True)
    cat = request.GET.get('category', '')
    valid = dict(Video.CATEGORY_CHOICES)
    if cat in valid:
        qs = qs.filter(category=cat)
    else:
        cat = ''
    page = Paginator(qs, 18).get_page(request.GET.get('page'))
    used = set(Video.objects.filter(is_published=True).values_list('category', flat=True))
    featured = None
    if not cat and page.number == 1:
        featured = qs.filter(is_featured=True).first() or qs.first()
    return render(request, 'videos/video_list.html', {
        'videos': page, 'featured': featured, 'current_category': cat,
        'categories': [(k, v) for k, v in Video.CATEGORY_CHOICES if k in used],
        'total': Video.objects.filter(is_published=True).count(),
    })


# روابط الفيديوهات القديمة بالعربي (اتغيرت لروابط إنجليزي) -> 301 عشان جوجل ميشوفهاش 404
OLD_SLUGS = {
    'ربما-تأخر-ما-تتمناه-لكن-الله-لا-يؤخر-العطاء-إلا-لخير': 'wa-lasawfa-yutika-rabbuka',
    'علم-يفهم-أثر-يبقى': 'first-quran-class-free-trial',
    'تنبيه-مهم-بشأن-نطق-حرف-الضاد-تعليم-القرآن-للأطفال': 'dad-letter-pronunciation-kids',
    'الصلاة-ليست-مجرد-عبادة-بل-هي-صلتك-بربك': 'prayer-is-your-connection-with-allah',
    # الفيديوهات القصيرة بتاعة 19 ديسمبر 2026 نزلت الأول بروابط عامة، وبعد ما اتفرجنا عليها خدت روابط بموضوعها
    'quran-learning-journey-short-1': 'kids-daily-adhkar-page',
    'quran-learning-journey-short-2': 'ramadan-page-khatma-plans-kids',
    'quran-learning-journey-short-3': 'juz-amma-challenge-30-days-kids',
    'quran-learning-journey-short-4': 'ramadan-page-khatma-plans-kids',  # نفس فيديو رمضان مرفوع مرتين
    'quran-learning-journey-short-5': 'quran-surah-certificate-for-kids',
    'quran-learning-journey-short-6': 'quran-surahs-explained-for-kids',
    'quran-learning-journey-short-7': 'islamic-manners-for-kids',
    'quran-learning-journey-short-8': 'quran-tasmee-recite-from-memory',
    'quran-learning-journey-short-9': 'arbaeen-nawawi-for-kids',
    'quran-learning-journey-short-10': 'friday-family-quran-quiz',
}


def _loose(slug):
    """الروابط القديمة اتنشرت بأكتر من كتابة: «يبقي» بدل «يبقى»، و«تتمناهلكن» من غير شرطة (Search Console: 404)"""
    return slug.replace('-', '').replace('ى', 'ي')


_OLD_LOOSE = {_loose(k): v for k, v in OLD_SLUGS.items()}


def video_detail(request, slug):
    try:
        video = Video.objects.get(slug=slug, is_published=True)
    except Video.DoesNotExist:
        target = OLD_SLUGS.get(slug) or _OLD_LOOSE.get(_loose(slug))
        if target:
            return redirect('video_detail', slug=target, permanent=True)
        raise Http404
    Video.objects.filter(pk=video.pk).update(views_count=F('views_count') + 1)
    related = list(Video.objects.filter(is_published=True, category=video.category).exclude(pk=video.pk)[:6])
    if len(related) < 6:
        related += list(Video.objects.filter(is_published=True).exclude(pk__in=[video.pk] + [v.pk for v in related])[:6 - len(related)])
    ctx = {'video': video, 'related': related}
    if video.is_english:
        ctx['LANG'] = 'en'
        ctx['ALT_URL'] = '/videos/'
    return render(request, 'videos/video_detail.html', ctx)
