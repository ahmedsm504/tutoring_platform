from django.db import migrations

# الدفعة التالتة: أسئلة ليها ظهور عالي في جوجل وصفحاتها مقفولة -> مقالات كاملة
# (السور اللي بتنتهي بالراء، سور يوم الجمعة، الفرق بين الآية والسورة، معنى أم الكتاب)
# + عنوان جديد وجدول لـ«أنواع المدود مع الأمثلة» (أكتر صفحة بتظهر في البحث)
TARGETS = ['madd-types-tajweed']
REFRESH = [
    'fasila-verse-endings-in-the-quran',
    'number-of-quran-verses-6236',
    'surah-kahf-friday-timing',
    'tafsir-surat-al-fatiha-kamila',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    seed_articles(apps, schema_editor)
    apply_merges(apps, TARGETS, refresh=REFRESH)


class Migration(migrations.Migration):
    dependencies = [('blog', '0161_batch2_kids_tajweed')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
