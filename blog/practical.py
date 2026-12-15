"""Curated reading paths on the Arabic blog."""
from .models import Post


PATHS = (
    ('متابعة طفلك', (
        'saudi-school-quran-routine',
        'siblings-quran-lessons',
        'quran-parent-progress-note',
        'shy-child-online-recitation',
        'quran-homework-after-absence',
    )),
    ('الحفظ والمراجعة', (
        'quran-shift-work-plan',
        'exam-week-quran-review',
        'hifz-page-boundaries',
        'hifz-partner-protocol',
        'hifz-quarter-check',
    )),
    ('تدريبات التجويد', (
        'madd-wasl-waqf-practice',
        'madd-alif-ya-waw-lab',
        'tajweed-noon-four-cards',
        'qalqalah-stop-drill',
        'tajweed-mim-shafawi-lab',
    )),
    ('الحلقة عن بُعد', (
        'online-quran-sound-check',
        'online-quran-lesson-comparison',
        'saudi-online-quran-time-confirmation',
        'quran-teen-self-review',
        'quran-first-reading-or-hifz',
    )),
)


def reading_paths():
    slugs = [slug for _, group in PATHS for slug in group]
    titles = dict(Post.objects.indexable().filter(slug__in=slugs).values_list('slug', 'title'))
    return [(name, [(slug, titles[slug]) for slug in group if slug in titles])
            for name, group in PATHS if any(slug in titles for slug in group)]


# Link an explanation to a specific exercise without replacing editorial content.
PRACTICE = {
    'madd-types-tajweed': 'madd-wasl-waqf-practice',
    'madd-farq-and-tamkin': 'madd-alif-ya-waw-lab',
    'qalqalah-rules': 'qalqalah-stop-drill',
    'noon-sakinah-tanween-rules': 'tajweed-noon-four-cards',
    'idgham-with-and-without-ghunnah': 'tajweed-noon-four-cards',
    'surat-at-tur-for-kids': 'quran-parent-progress-note',
    'surah-al-baqarah-hifz-plan': 'hifz-page-boundaries',
    'learn-quran-online-for-kids': 'quran-first-reading-or-hifz',
}


def practice_link(slug):
    target = PRACTICE.get(slug)
    if target:
        return Post.objects.indexable().filter(slug=target).only('slug', 'title').first()
