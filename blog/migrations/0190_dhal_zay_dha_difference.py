from django.db import migrations

# مقال جديد: «الفرق بين الذال والزاي والظاء في النطق» + روابط له من مقالي الصفير والشدة والرخاوة
REFRESH = [
    'safir-letters-sad-zay-sin',
    'shidda-rakhawa-letters',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    from django.core.cache import cache
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0189_upgrade_warsh_muzzammil_shuba')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
