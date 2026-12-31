from django.db import migrations

# مقال جديد: تفسير «إن يمسسكم قرح فقد مس القوم قرح مثله وتلك الأيام نداولها بين الناس» (آل عمران 140) وسبب نزولها
# بعد غزوة أحد. الرابط القديم tafsir-ayah-tilka-al-ayyam-nudawiluha بقى يحول للمقال الجديد بدل قسمه في
# «وقفات مع آيات مختارة (2)». + روابط ليه من تفسير آل عمران الكاملة والوقفات وفهرس تفسير الآيات.
# الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-al-imran-kamila',
    'tafsir-ayah-waltakun-minkum-ummatun',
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
    dependencies = [('blog', '0239_boost_links_marsad_shams_isra_hifz')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
