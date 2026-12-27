from django.db import migrations

# مقالين جداد: تفسير «وإذا سألك عبادي عني فإني قريب» (البقرة 186) وتفسير «ظهر الفساد في البر والبحر» (الروم 41)
# بدل سؤال معنى آية الروم. + روابط ليهم من تفسير البقرة كاملة ووقفات البقرة (2) وتفسير الروم كاملة والصفحة المجمعة
# اللي كان فيها قسم آية الروم. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-al-baqarah-kamila',
    'tafsir-ayah-ashaddu-hubban-lillah',
    'tafsir-surat-ar-rum-kamila',
    'tafsir-surat-al-ankabut',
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
    dependencies = [('blog', '0202_amana_ar_rasul_khawatim_baqarah')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
