from django.db import migrations

# مقال جديد: «يا أيها» مد متصل أم منفصل؟ (بدل سؤال الموقع عن نوع المد في «يا أيها»، والسؤال بيتحول له)
# + روابط ليه من مقال قصر المنفصل لحفص من طريق الطيبة ومقال الألفات التي تحذف في الوصل،
# وتفسير «يا أيها المدثر» كان بيربط بالسؤال نفسه فبقى يربط بالمقال.
# الوصف المنشور لجوجل (SearchRevision) للصفحات اللي اتعدلت بيفضل زي ما هو.
REFRESH = [
    'hafs-tayyiba-qasr-munfasil',
    'alifs-dropped-in-wasl',
    'tafsir-ayah-ya-ayyuha-al-muddaththir',  # كان بيربط بالسؤال اللي اتحول للمقال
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
    dependencies = [('blog', '0227_upgrade_ummalkitab_prophets_maliyah_duri')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
