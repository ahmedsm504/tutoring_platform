from django.db import migrations

# تحسين 4 مقالات (دفعة C، 30 ديسمبر): خطة حفظ سورة البقرة (تقسيم الأرباع العشرين وخطة 100 يوم)،
# الفرق بين رواية قالون وحفص (جدول، والفرق بين قالون وورش، وإمالة «هار»)، تفسير «فالله خير حافظا وهو أرحم الراحمين»
# (جدول، قراءة «حفظا»، سنة الوداع، وحذف القوائم المكررة)، وSurah At-Takathur in English (ترجمة كاملة بالنطق،
# وتصحيح المد العارض في «المقابر»). إجابة مباشرة بعد المقدمة، أسئلة شائعة جديدة، روابط التجويد والفيديو،
# وروابط سياقية لها من 8 مقالات قريبة بنص البحث الأساسي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'surah-al-baqarah-hifz-plan',
    'qalun-riwaya-usul',
    'tafsir-ayah-fallahu-khayrun-hafiza',
    'surah-at-takathur-full-tafsir-english',
    'surat-al-baqara-for-kids',
    'memorizing-juz-and-hizb-starts',
    'usul-and-farsh-in-qiraat',
    'ifrad-and-jam-al-qiraat',
    'allah-name-al-barr-meaning',
    'tafsir-ayah-wa-ayyuba-idh-nada-rabbah',
    'surah-at-takathur-for-kids-english',
    'surah-al-asr-full-tafsir-english',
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
    dependencies = [('blog', '0230_boost_links_20261230')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
