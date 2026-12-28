from django.db import migrations

# تحسين 3 مقالات في المركز 10–13: «تفسير سورة النصر كاملة»، «فبأي آلاء ربكما تكذبان»، و«Surah Al-Adiyat in English».
# إجابة مباشرة وجدول ملخص، عناوين بصيغة بحث الناس، جدول مواضع «فبأي آلاء» الـ31، ترجمة العاديات آية آية،
# أسئلة شائعة جديدة، تصحيح نسبة روايات (رواية «ما صلى صلاة» للبخاري، «اللهم فقهه في الدين»)، حذف القوائم المكررة،
# روابط التجويد والسور المجاورة، وروابط لها من الكافرون والمسد والرحمن للأطفال والشكر والزلزلة والقارعة.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-an-nasr-kamila',
    'tafsir-ayah-fabiayyi-ala-i-rabbikuma',
    'surah-al-adiyat-full-tafsir-english',
    'tafsir-surat-al-kafirun-kamila',
    'tafsir-surat-al-masad-kamila',
    'surat-ar-rahman-for-kids',
    'shukr-gratitude-in-the-quran',
    'surah-az-zalzalah-full-tafsir-english',
    'surah-al-qariah-full-tafsir-english',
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
    dependencies = [('blog', '0209_upgrade_muddaththir_muhammadun_latif')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
