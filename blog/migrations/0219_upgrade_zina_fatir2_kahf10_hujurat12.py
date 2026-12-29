from django.db import migrations

# تحسين 4 مقالات في المركز 7–17: «إنا جعلنا ما على الأرض زينة لها» (الكهف 7)، «ما يفتح الله للناس من رحمة»
# (فاطر 2)، «ربنا آتنا من لدنك رحمة وهيئ لنا من أمرنا رشدا» (الكهف 10)، و«اجتنبوا كثيرا من الظن» (الحجرات 12).
# إجابة مباشرة بعد المقدمة، جدول ملخص، عناوين بصيغة بحث الناس، أسئلة شائعة جديدة، تصحيحات، وروابط التجويد
# والفيديو، وروابط لها من مقالات قريبة بنص البحث الرئيسي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-ja-alna-ma-ala-al-ardi-zinatan',
    'tafsir-ayah-ma-yaftahi-allahu-linnasi',
    'tafsir-ayah-rabbana-atina-min-ladunka-rahma',
    'tafsir-ayah-ijtanibu-kathiran-min-az-zann',
    'tafsir-surat-al-kahf-kamila',
    'tafsir-ayah-innama-al-hayatu-ad-dunya-laibun',
    'rahma-mercy-in-the-quran',
    'tafsir-ayah-hasbiya-allahu',
    'ashab-al-kahf-story-for-kids',
    'surat-al-hujurat-for-kids',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges
    from django.core.cache import cache
    Post = apps.get_model('blog', 'Post')
    Revision = apps.get_model('blog', 'SearchRevision')
    live = dict(Revision.objects.filter(post__slug__in=REFRESH).values_list('post_id', 'post__meta_description'))
    apply_merges(apps, [], refresh=REFRESH)
    for pk, meta in live.items():
        Post.objects.filter(pk=pk).update(meta_description=meta)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0218_muminun_84_and_taha_52')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
