from django.db import migrations


def add_studies(apps, schema_editor):
    from content_seed.seeding import seed_articles
    from django.core.cache import cache
    seed_articles(apps, schema_editor)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0182_link_worthy_english_articles')]
    operations = [migrations.RunPython(add_studies, migrations.RunPython.noop)]
