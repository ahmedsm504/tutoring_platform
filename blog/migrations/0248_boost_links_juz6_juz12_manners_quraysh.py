from django.db import migrations

# روابط داخلية سياقية لصفحات في المركز 4–12: الجزء السادس والجزء الثاني عشر مكتوبين، أسئلة عن الأخلاق للأطفال،
# Surah Quraysh for kids، جدول متابعة حفظ جزء تبارك، سورة فاطر للأطفال،
# جدول حفظ القرآن في سنتين، السور التي نزلت كاملة مرة واحدة، وجدول حفظ سورة المائدة.
# الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'best-age-to-start-hifz',
    'juz-11-themes-and-summary',
    'juz-12-memorization-plan',
    'juz-12-themes-and-summary',
    'juz-4-memorization-plan',
    'juz-5-themes-and-summary',
    'juz-tabarak-plan-for-adults',
    'kids-asking-permission-from-quran',
    'quran-30-juz-complete-guide',
    'quran-hifz-by-age-kids',
    'quran-one-page-daily',
    'surah-al-fil-for-kids-english',
    'surah-quraysh-full-tafsir-english',
    'surat-al-hujurat-for-kids',
    'surat-saba-for-kids',
    'tafsir-ayah-man-ahyaha-faka-annama-ahya',
    'tafsir-surat-al-kawthar-kamila',
    'tafsir-surat-al-maida',
    'tafsir-surat-al-mursalat-kamila',
    'tafsir-surat-an-nasr-kamila',
    'tafsir-surat-fatir-kamila',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges
    from django.core.cache import cache
    Post = apps.get_model('blog', 'Post')
    Revision = apps.get_model('blog', 'SearchRevision')
    live = dict(Revision.objects.filter(post__slug__in=REFRESH).values_list('post_id', 'post__meta_description'))
    apply_merges(apps, [], refresh=REFRESH)
    for pk, meta in live.items():
        Post.objects.filter(pk=pk).update(meta_description=meta)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0247_hunayn_and_sulaiman_ant')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
