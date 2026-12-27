from django.db import migrations


def run(apps, schema_editor):
    from careers.seed_more import seed
    seed(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('careers', '0007_jobopening_audience')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
