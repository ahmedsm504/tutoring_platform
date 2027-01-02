from django.db import migrations

# تحسين 4 مقالات (دفعة B، المركز 8–16، من غير تعديل من 45 يوم): «إن في ذلك لذكرى لمن كان له قلب» (ق 37)،
# «نبئ عبادي أني أنا الغفور الرحيم» (الحجر 49–50)، «إلا أمم أمثالكم» (الأنعام 38)، وSurah Al-Qiyamah in English:
# إجابة مختصرة، جدول، عناوين بألفاظ البحث (الفرق بين القلب والفؤاد، تكملة الآية، ترجمة معاني القيامة الأربعين آية)،
# أسئلة جديدة، حذف القوائم المكررة، وروابط التجويد والفيديو وتفسير السورة كاملة، مع روابط ليها من تفسير ق والحجر
# كاملة، والقلب والرحمة في القرآن، والحيوانات للأطفال، وملخص الجزء السابع، وتفسير المدثر والإنسان بالإنجليزي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-liman-kana-lahu-qalb',
    'tafsir-ayah-nabbi-ibadi-anni-ana-al-ghafur',
    'tafsir-ayah-illa-umamun-amthalukum',
    'surah-al-qiyamah-full-tafsir-english',
    'tafsir-surat-qaf-kamila',
    'the-heart-in-the-quran',
    'tafsir-surat-al-hijr-kamila',
    'rahma-mercy-in-the-quran',
    'animals-in-quran-for-kids',
    'juz-7-themes-and-summary',
    'surah-al-muddaththir-full-tafsir-english',
    'surah-al-insan-full-tafsir-english',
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
    dependencies = [('blog', '0252_ma_tatlu_ash_shayatin_and_ituni_bihi')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
