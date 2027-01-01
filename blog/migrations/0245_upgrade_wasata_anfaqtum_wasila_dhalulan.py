from django.db import migrations

# تحسين 4 مقالات تفسير آيات (دفعة B، المركز 7–16، من غير تعديل من 45 يوم): «وكذلك جعلناكم أمة وسطا» (البقرة 143)،
# «قل إن ربي يبسط الرزق... وما أنفقتم من شيء فهو يخلفه» (سبأ 39، مع قسم للآية 36)، «اتقوا الله وابتغوا إليه الوسيلة»
# (المائدة 35، وتخريج «الدعاء هو العبادة»)، و«فامشوا في مناكبها وكلوا من رزقه» (الملك 15): إجابة مختصرة، جدول، عناوين
# بألفاظ البحث، أسئلة جديدة عن الألفاظ اللي بتتلخبط على الناس، روابط التجويد والفيديو، وتبديل روابط تفسير السور
# القديمة بتفسير السورة كاملة، مع روابط ليها من تفسير البقرة والمائدة وسبأ كاملة وملخصات الأجزاء 2 و6 و29.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-ummatan-wasata',
    'tafsir-ayah-wa-ma-anfaqtum-fahuwa-yukhlifuh',
    'tafsir-ayah-wabtaghu-ilayhi-al-wasila',
    'tafsir-ayah-al-arda-dhalulan',
    'tafsir-surat-al-baqarah-kamila',
    'juz-2-themes-and-summary',
    'tafsir-surat-saba-kamila',
    'tafsir-surat-al-maida-kamila',
    'juz-6-themes-and-summary',
    'juz-29-themes-and-summary',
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
    dependencies = [('blog', '0244_upgrade_tatajafa_khalaifa_qalam_en')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
