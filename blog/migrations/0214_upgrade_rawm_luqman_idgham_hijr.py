from django.db import migrations

# تحسين 4 مقالات في المركز 7–8: «الروم والإشمام»، «في أي سورة وردت وصايا لقمان لابنه»، «الفرق بين الإدغام الكامل
# والناقص»، و«Indeed, it is We who sent down the Reminder» (Surah Al-Hijr in English). إجابة مباشرة بعد المقدمة،
# جدول ملخص، عناوين بصيغة بحث الناس، أسئلة شائعة جديدة، تصحيحات (جداول لقمان المكسورة، نسبة قول «نخلقكم»)،
# وروابط التجويد للسور والفيديو، وروابط لها من مقالات قريبة بنص البحث الرئيسي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'rawm-ishmam-waqf-guide',
    'luqman-advice-children',
    'idgham-kamil-and-naqis',
    'surah-al-hijr-full-tafsir-english',
    'quran-waqf-signs-meaning',
    'tafsir-ayah-ataina-luqmana-al-hikma',
    'tafsir-surat-luqman',
    'idgham-mutajanisayn',
    'compilation-of-the-quran-english',
    'learning-arabic-through-quran-english',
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
    dependencies = [('blog', '0213_boost_links_hadid_najm_khatma15_questions')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
