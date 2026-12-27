from django.db import migrations

# مقال جديد: تفسير «آمن الرسول بما أنزل إليه من ربه والمؤمنون» (خواتيم سورة البقرة) بدل سؤال فضل آخر آيتين من
# البقرة. + روابط ليه من تفسير سورة البقرة كاملة ووقفات البقرة (3). الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-al-baqarah-kamila',
    'tafsir-ayah-udkhulu-fis-silmi-kaffa',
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
    dependencies = [('blog', '0201_category_arabic_names')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
