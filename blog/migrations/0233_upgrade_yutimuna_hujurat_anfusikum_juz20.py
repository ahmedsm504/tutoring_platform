from django.db import migrations

# تحسين 4 مقالات في المركز 10–15 (31 ديسمبر): «ويطعمون الطعام على حبه» (إجابة مختصرة عن «آيات تقرأ على الطعام
# للمحبة»، جدول الآيتين، التولة والرقية الشرعية، سنة الطعام، وتصحيح رابط تفسير الإنسان)، تفسير سورة الحجرات
# (سورة الآداب: إجابة مختصرة، جدول الآداب، الآيتان 16 و18 اللتان كانتا ناقصتين، معاني الكلمات كاملة، وشرح
# للأطفال)، «وفي أنفسكم أفلا تبصرون» (إجابة مختصرة، جدول، تصحيح «أفلا تعقلون»، وروابط الذاريات الصحيحة)،
# وJuz 20 in English (البداية والنهاية بالآيات والصفحات، Para 20، وتصحيح رابط العنكبوت)، مع روابط لها من 7 مقالات.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-wa-yutimuna-at-taam',
    'tafsir-surat-al-hujurat-kamila',
    'tafsir-ayah-wa-fi-anfusikum',
    'juz-20-of-the-quran-summary-english',
    'tafsir-surat-al-jinn',
    'kids-family-ties-from-quran',
    'surat-al-hujurat-for-kids',
    'surat-adh-dhariyat-for-kids',
    'tafsir-ayah-allahu-yatawaffa-al-anfusa',
    'surah-al-qasas-full-tafsir-english',
    'surah-al-ankabut-full-tafsir-english',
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
    dependencies = [('blog', '0232_upgrade_ya_zawaid_haa_naktubu')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
