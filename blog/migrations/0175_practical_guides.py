from django.db import migrations


def publish(apps, schema_editor):
    from content_seed.seeding import seed_articles
    from django.core.cache import cache

    seed_articles(apps, schema_editor)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0174_weekly_safir_letters_article')]
    operations = [migrations.RunPython(publish, migrations.RunPython.noop)]
