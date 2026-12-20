from django.db import migrations

# مقال جديد: «المرأة الوحيدة التي ذكر اسمها في القرآن» + روابط له من مقالين عن سورة مريم ومن فهرس موضوعات القرآن
REFRESH = [
    'tafsir-surat-maryam-kamila',
    'surat-maryam-for-kids',
    'quran-topics-encyclopedia',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    from django.core.cache import cache
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0186_makki_madani_surahs')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
