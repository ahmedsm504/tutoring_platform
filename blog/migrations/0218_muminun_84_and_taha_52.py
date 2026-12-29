from django.db import migrations

# مقالان جديدان: تفسير «قل لمن الأرض ومن فيها إن كنتم تعلمون» (المؤمنون 84–89)
# و"My Lord Neither Errs Nor Forgets" (Quran 20:52) بالإنجليزي. + روابط ليهم من تفسير سورة المؤمنون كاملة
# وSurah Taha Full Tafsir in English. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-al-muminun-kamila',
    'surah-taha-full-tafsir-english',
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
    dependencies = [('blog', '0217_zumar_53_and_46_tafsir')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
