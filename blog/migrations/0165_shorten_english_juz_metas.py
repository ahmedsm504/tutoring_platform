from django.db import migrations

SLUGS = [f'juz-{n}-of-the-quran-summary-english' for n in (7, 8, 9, 23)]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges
    apply_merges(apps, [], refresh=SLUGS)


class Migration(migrations.Migration):
    dependencies = [('blog', '0164_quran_waqf_signs_article')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
