from datetime import date

from django.db import migrations


def seed(apps, schema_editor):
    Competition = apps.get_model('contest', 'Competition')
    Competition.objects.get_or_create(slug='ramadan-1448', defaults={
        'title': 'مسابقة رمضان القرآنية 1448', 'start_date': date(2027, 2, 8), 'days': 30, 'registration_open': True})


class Migration(migrations.Migration):
    dependencies = [('contest', '0001_initial')]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
