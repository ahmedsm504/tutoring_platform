from django.db import migrations

# مقالان جديدان: تفسير «واتبعوا ما تتلو الشياطين على ملك سليمان» (البقرة 102) وتفسير «وقال الملك ائتوني به
# أستخلصه لنفسي» (يوسف 54-55). + روابط ليهم من تفسير البقرة كاملة، وتفسير يوسف كاملة، وفهرس تفسير الآيات.
# الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-al-baqarah-kamila',
    'tafsir-surat-yusuf-kamila',
    'tafsir-ayat-index-by-surah',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    from django.core.cache import cache
    Post = apps.get_model('blog', 'Post')
    Revision = apps.get_model('blog', 'SearchRevision')
    live = dict(Revision.objects.filter(post__slug__in=REFRESH).values_list('post_id', 'post__meta_description'))
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)
    for pk, meta in live.items():
        Post.objects.filter(pk=pk).update(meta_description=meta)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0251_inna_nahnu_nazzalna_15_9_and_am_yahsuduna')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
