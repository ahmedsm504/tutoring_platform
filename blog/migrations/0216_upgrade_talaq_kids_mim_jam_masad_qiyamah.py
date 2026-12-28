from django.db import migrations

# تحسين 4 مقالات في المركز 7–18: «تفسير سورة الطلاق للأطفال»، «ميم الجمع عند حفص» (صلة ميم الجمع)،
# «About whom was Surah Al-Masad revealed» (Surah Al-Masad in English)، و«تفسير سورة القيامة كاملة».
# إجابة مباشرة بعد المقدمة، جدول ملخص، عناوين بصيغة بحث الناس، أسئلة شائعة جديدة، تصحيحات (سورة النساء القصرى،
# عدد مرات ذكر التقوى، مثال الإخفاء الشفوي في ميم الجمع، علة منع الروم والإشمام، تخريج «سبحانك فبلى»)،
# وروابط التجويد للسور والفيديو، وروابط لها من مقالات قريبة بنص البحث الرئيسي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'surat-at-talaq-for-kids',
    'silat-mim-al-jam-qiraat',
    'surah-al-masad-full-tafsir-english',
    'tafsir-surat-al-qiyamah-kamila',
    'tafsir-ayah-man-yattaqi-allah-makhraja',
    'surat-at-taghabun-for-kids',
    'meem-sakinah-rules',
    'surah-an-nasr-full-tafsir-english',
    'surah-al-masad-for-kids-english',
    'juz-29-themes-and-summary',
    'nafs-types-in-the-quran',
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
    dependencies = [('blog', '0215_ma_jitum_bihi_as_sihr')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
