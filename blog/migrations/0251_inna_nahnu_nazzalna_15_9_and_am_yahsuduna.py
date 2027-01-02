from django.db import migrations

# مقالان جديدان: «Quran 15:9: Indeed, It Is We Who Sent Down the Reminder» بالإنجليزي، وتفسير «أم يحسدون الناس على
# ما آتاهم الله من فضله» (النساء 54). + روابط ليهم من تفسير الحجر بالإنجليزي، وفهرس الآيات بالإنجليزي، وتفسير سورة
# النساء كاملة، وفهرس تفسير الآيات. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'surah-al-hijr-full-tafsir-english',
    'quran-verses-explained-english-index',
    'tafsir-surat-an-nisa-kamila',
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
    dependencies = [('blog', '0250_boost_upgrade_fitna_zur_fitra_shura')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
