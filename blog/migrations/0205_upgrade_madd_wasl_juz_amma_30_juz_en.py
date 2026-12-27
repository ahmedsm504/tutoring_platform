from django.db import migrations

# تحسين 4 مقالات في المركز 6–20: أنواع المدود في التجويد، البدء بهمزة الوصل، لماذا سمي جزء عم بهذا الاسم،
# و The 30 Juz of the Quran بالإنجليزي. إجابة مباشرة بعد المقدمة، عناوين بصيغة أسئلة الباحثين، أسئلة شائعة جديدة،
# تصحيحات (أطول وأقصر سور جزء عم، السور المدنية فيه، تخريج حديث الماهر بالقرآن، مثال «نوحيها»)، حذف جدول مكرر،
# نقل قائمة الأجزاء لأول المقال الإنجليزي، وروابط (تجويد الفاتحة والعلق والنبأ، فيديو تحدي جزء عم، قارئ الأجزاء)
# + روابط لها من 6 مقالات قريبة. العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'madd-types-tajweed',
    'hamzat-wasl-ibtida',
    'why-is-it-called-juz-amma',
    '30-juz-of-the-quran-guide-english',
    'fasila-verse-endings-in-the-quran',
    'alifs-dropped-in-wasl',
    'juz-30-themes-and-summary',
    'juz-amma-plan-for-adults',
    'madinah-vs-indopak-mushaf-english',
    'finish-quran-in-ramadan-english',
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
    dependencies = [('blog', '0204_boost_links_kids_khatma_adhkar')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
