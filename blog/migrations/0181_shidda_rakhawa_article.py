from django.db import migrations

# مقال جديد: «الشدة والرخاوة والتوسط» (بدل السؤال اللي بياخد ظهور في جوجل) + روابط له من مقالين قريبين
REFRESH = [
    'qalqalah-rules',
    'pronouncing-kaf-correctly',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    from django.core.cache import cache
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0180_idgham_kamil_naqis_article')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
