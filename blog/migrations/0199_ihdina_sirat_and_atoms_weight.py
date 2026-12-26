from django.db import migrations

# مقالين جداد: تفسير «اهدنا الصراط المستقيم» (بدل سؤال الصراط المستقيم في الفاتحة) و«Whoever does an atom's
# weight of good will see it» (الزلزلة 7-8 بالإنجليزي). + روابط ليهم من تفسير الفاتحة، وأخطاء الفاتحة، وتفسير
# الزلزلة بالإنجليزي، وفهرس الآيات بالإنجليزي. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-al-fatiha-kamila',
    'common-mistakes-surat-al-fatiha',
    'surah-az-zalzalah-full-tafsir-english',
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
    dependencies = [('blog', '0198_majreha_imala_and_aajamiyy_tasheel')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
