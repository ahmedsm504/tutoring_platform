from django.db import migrations

# مقالين جداد: «And We have made the Quran easy for remembrance» (القمر 54:17) بالإنجليزي، لأن الناس بتدور
# بنص الآية وبتوصل لصفحة تفسير سورة القمر كلها، و«مثل الذين اتخذوا من دون الله أولياء كمثل العنكبوت» (العنكبوت 41)
# لأن الناس بتدور بنص الآية وبتوصل لصفحة الآية بس. + روابط ليهم من 5 مقالات (منها فهرس التفسير) قريبة، وتصحيح حكم القاف في تجويد
# «القرآن» في مقال «ولقد يسرنا القرآن للذكر». الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'surah-al-qamar-full-tafsir-english',
    'quran-verses-explained-english-index',
    'tafsir-surat-al-ankabut-kamila',
    'spider-in-the-quran',
    'tafsir-ayat-index-by-surah',
    'tafsir-ayah-walaqad-yassarna-al-quran-lidh-dhikr',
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
    dependencies = [('blog', '0194_upgrade_baqarah_plan_dhariyat_kids_dukhan')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
