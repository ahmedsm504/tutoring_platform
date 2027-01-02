from django.db import migrations

# مقالان جديدان: تفسير «إذ يقول لصاحبه لا تحزن إن الله معنا» (التوبة 40) وقصة الغار، و«Salamun Ala Nuhin Fil Alamin»
# (الصافات 79) بالإنجليزي. الرابط القديم tafsir-ayah-la-tahzan-inna-allaha-maana بقى يحول للمقال الجديد بدل قسمه في
# «وقفات الأنفال والتوبة». + روابط ليهم من تفسير التوبة كاملة، ووقفات الأنفال والتوبة، وتفسير الصافات بالإنجليزي،
# وفهرسي تفسير الآيات. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-at-tawbah-kamila',
    'tafsir-surat-al-anfal',
    'surah-as-saffat-full-tafsir-english',
    'tafsir-ayat-index-by-surah',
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
    dependencies = [('blog', '0253_boost_upgrade_qalb_nabbi_umam_qiyamah')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
