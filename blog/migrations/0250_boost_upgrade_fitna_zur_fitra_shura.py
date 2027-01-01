from django.db import migrations

# تحسين 4 مقالات تفسير آيات (دفعة A، المركز 8–19، من غير تعديل من 45 يوم): «وجعلنا بعضكم لبعض فتنة أتصبرون»
# (الفرقان 20)، «والذين لا يشهدون الزور وإذا مروا باللغو مروا كراما» (الفرقان 72–73)، «فطرت الله التي فطر الناس
# عليها» (الروم 30)، و«وأمرهم شورى بينهم» (الشورى 38): إجابة مختصرة، جدول، عناوين بألفاظ البحث، أسئلة جديدة عن
# الألفاظ اللي بتتلخبط على الناس، حذف الأقسام المكررة، روابط التجويد والفيديو وتفسير السورة كاملة، مع روابط ليها
# من تفسير الفرقان والشورى كاملة، والفطرة في القرآن، وملخصات الأجزاء 18 و19 و25.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-jaalna-badakum-libadin-fitnatan',
    'tafsir-ayah-la-yashhaduna-az-zur',
    'tafsir-ayah-fitrata-allahi-allati-fatara-an-nas',
    'tafsir-ayah-wa-amruhum-shura-baynahum',
    'tafsir-surat-al-furqan-kamila',
    'juz-18-themes-and-summary',
    'juz-19-themes-and-summary',
    'fitra-in-the-quran',
    'tafsir-surat-ash-shura-kamila',
    'juz-25-themes-and-summary',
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
    dependencies = [('blog', '0249_boost_upgrade_shidda_tur_kids_noon_haa_kinaya')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
