from django.db import migrations

# تحسين 3 مقالات في المركز 4–13 (اللي فاتت عليها 45 يوم من غير تعديل): «تتجافى جنوبهم عن المضاجع»
# (إجابة مختصرة، جدول، أقوال المراد بالآية مع حديث أنس عند الترمذي، دمج «موانع القيام» و«المراجعة» في خطوات
# عملية واحدة، أسئلة جديدة، وتصحيح رابط تفسير السجدة)، «وهو الذي جعلكم خلائف الأرض» (إجابة مختصرة، جدول،
# قسم جديد بألفاظ الآيات القريبة «فضل الله بعضكم على بعض» في النساء والنحل والزخرف وفاطر والإسراء، وإن القرآن
# مافيهوش «خلقناكم طبقات»، واختصار الأحاديث المكررة)، وSurah Al-Qalam in English (إجابة مباشرة عن الـ fault-finder
# في 68:10-11 مع الحجرات والهمزة وحديث تتبع العورات، وجدول، وأسئلة جديدة)، مع روابط ليها من ملخص الجزء 21
# ومراجعة الحفظ في قيام الليل وتفسير الأنعام كاملة وملخص الجزء 8 وتفسير الهمزة وJuz 29 بالإنجليزي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-tatajafa-junubuhum',
    'tafsir-ayah-jaalakum-khalaifa-al-ard',
    'surah-al-qalam-full-tafsir-english',
    'juz-21-themes-and-summary',
    'revising-hifz-in-night-prayer',
    'tafsir-surat-al-anam-kamila',
    'juz-8-themes-and-summary',
    'surah-al-humazah-full-tafsir-english',
    'juz-29-of-the-quran-summary-english',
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
    dependencies = [('blog', '0243_upgrade_umm_musa_ridwan_juz19_en')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
