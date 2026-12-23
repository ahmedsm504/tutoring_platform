from django.db import migrations

# مقال جديد بالإنجليزي: «There is nothing like unto Him, and He is the All-Hearing, the All-Seeing» (الشورى 11)
# لأن الناس بتدور بنص الآية وبتوصل لصفحة تفسير السورة كلها. + روابط له من تفسير الشورى بالإنجليزي وفهرس الآيات،
# والرابط القديم laysa-kamithlihi-shay-meaning-english بقى بيحوّل عليه. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'surah-ash-shura-full-tafsir-english',
    'quran-verses-explained-english-index',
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
    dependencies = [('blog', '0192_upgrade_buruj_jinn_kawthar')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
