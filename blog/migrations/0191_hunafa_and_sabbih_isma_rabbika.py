from django.db import migrations

# مقالان جديدان: «معنى حنفاء في سورة البينة» و«سبح اسم ربك الأعلى» + روابط لهما من مقالات قريبة وفهرس تفسير الآيات
REFRESH = [
    'tafsir-surat-al-bayyina-kamila',
    'tafsir-ayah-inna-ibrahima-kana-umma',
    'tafsir-surat-al-ala-kamila',
    'reciting-quran-in-ruku-sujud',
    'tafsir-ayat-index-by-surah',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    from django.core.cache import cache
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0190_dhal_zay_dha_difference')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
