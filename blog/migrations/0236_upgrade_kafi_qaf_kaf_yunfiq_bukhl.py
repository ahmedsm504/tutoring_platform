from django.db import migrations

# تحسين 4 مقالات (دفعة B، 31 ديسمبر): «أليس الله بكاف عبده» (إجابة مختصرة، جدول، معنى «ويخوفونك بالذين من دونه»،
# قراءة «عباده»، وتصحيح رابط تفسير الزمر)، Qaf vs Kaf (هل سورة ق هي الكهف؟ ومعنى ق، وتصحيح مخرج الكاف)،
# «لينفق ذو سعة من سعته» (إجابة مختصرة، جدول، «لينفق كل ذي سعة» خطأ شائع، وتصحيح قلقلة «رزقه»)،
# وآيات البخل في القرآن (جدول الآيات بمواضعها، وتخريج الأحاديث، وخمس آيات جامعة في الأخلاق)، مع روابط لها من 5 مقالات.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-alaysa-allahu-bikafin-abdah',
    'qaf-vs-kaf-english',
    'tafsir-ayah-li-yunfiq-dhu-saatin-min-saatih',
    'generosity-and-stinginess-in-the-quran',
    'juz-24-themes-and-summary',
    'surah-qaf-full-tafsir-english',
    'qalqalah-rules-english',
    'tafsir-surat-at-talaq-kamila',
    'tafsir-ayah-yadaka-maghlulatan',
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
    dependencies = [('blog', '0235_madd_al_leen')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
