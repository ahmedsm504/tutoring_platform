from django.db import migrations

# تحسين 4 مقالات (دفعة C، المركز 13–18، من غير تعديل من 45 يوم): تفسير سورة النساء (وقفات)، أسماء الله الحسنى:
# الرفيق والرقيب وغيرهما، إهداء ثواب قراءة القرآن للميت، وJuz 4 of the Quran بالإنجليزي:
# إجابة مختصرة، جداول (مقاصد سورة النساء، مادة «رفق» في القرآن، أقوال المذاهب الأربعة، بداية ونهاية Para 4)،
# عناوين بألفاظ البحث، أسئلة جديدة، تصحيحات (فهارس مقطوعة بـ«…»، فجوة الآيات 44-57، اسم Lan Tanalu)،
# وروابط التجويد والفيديو والتفسير الكامل، مع روابط ليها من 8 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-an-nisa',
    'allah-name-ar-rafiq-meaning',
    'gifting-quran-reward-to-deceased',
    'juz-4-of-the-quran-summary-english',
    'taking-fee-for-teaching-quran',
    'yasin-for-the-dying',
    'kids-quran-reward-system',
    'prisoners-in-the-quran',
    'surat-an-nisa-for-kids',
    'saying-sadaqa-allahu-al-azim',
    'surah-al-imran-full-tafsir-english',
    'surah-an-nisa-full-tafsir-english',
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
    dependencies = [('blog', '0255_boost_links_tajweed_course_jathiya_fath_nawawi')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
