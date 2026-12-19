from django.db import migrations

# مقال جديد: «كم عدد السور المكية والمدنية في القرآن؟» + روابط له من مقالين قريبين
REFRESH = [
    'languages-in-the-quran',
    'number-of-quran-verses-6236',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    from django.core.cache import cache
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0185_ayat_plural_fix')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
