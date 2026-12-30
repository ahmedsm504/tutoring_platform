from django.db import migrations

# تحسين 3 مقالات في المركز 9–10: «سورة تقرأ يوم الجمعة»، «ربي إني لما أنزلت إلي من خير فقير»، و«اللحن الجلي والخفي».
# إجابة مباشرة بصيغة البحث بعد المقدمة، عناوين بصيغة أسئلة الناس، أسئلة شائعة جديدة، تصحيحات وحذف المكرر،
# روابط التجويد والفيديو، وروابط سياقية لها من 6 مقالات قريبة بنص البحث الأساسي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'friday-surahs-sunnah',
    'tafsir-ayah-rabbi-inni-lima-anzalta-ilayya-faqir',
    'lahn-jali-khafi-examples',
    'surat-al-jumua-for-kids',
    'tafsir-ayah-idha-nudiya-lis-salat-yawm-al-jumua',
    'etiquette-of-dua-in-the-quran',
    'surah-waqiah-for-rizq',
    'makharij-al-huruf',
    'beginner-memorizer-mistakes',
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
    dependencies = [('blog', '0225_shuara_62_and_friday_fajr_english')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
