from django.db import migrations

# روابط داخلية سياقية لصفحات في المركز 4–12: سور يوم الجمعة، عدد آيات القرآن، الفرق بين حفص وشعبة،
# تفسير التغابن والعلق والجن والبروج كاملة، سورة عبس مكتوبة، المطففين للأطفال، حروف الصفير.
# الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'abasa-blind-man-story-for-kids',
    'allah-name-ad-dayyan-meaning',
    'allah-name-al-majid-meaning',
    'allah-name-al-muqit-meaning',
    'anam-ten-commandments',
    'asbab-al-nuzul-explained',
    'hafs-and-warsh-differences',
    'justice-in-the-quran',
    'juz-28-themes-and-summary',
    'juz-30-themes-and-summary',
    'juz-tabarak-plan-for-adults',
    'kids-who-forget-quickly',
    'olive-in-the-quran',
    'qiraa-riwaya-tariq-difference',
    'small-letters-in-mushaf',
    'surat-al-kahf-for-kids',
    'surat-al-muzzammil-for-kids',
    'tafsir-ayah-min-azwajikum-wa-awladikum-aduwwan',
    'tafsir-ayah-wa-man-yumin-billah-yahdi-qalbah',
    'tafsir-surat-al-ahqaf-kamila',
    'tafsir-surat-al-jumuah-kamila',
    'tafsir-surat-al-mutaffifin-kamila',
    'tajweed-applied-anbiya-duas',
    'tajweed-applied-hijr-ending',
    'tajweed-applied-surat-abasa',
    'why-is-it-called-juz-amma',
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
    dependencies = [('blog', '0221_yusuf_86_and_hashr_59_9')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
