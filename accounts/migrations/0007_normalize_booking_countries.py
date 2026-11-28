from django.db import migrations


def run(apps, schema_editor):
    """«السعودية» و«المملكة العربية السعودية» و«KSA»... اسم واحد لكل دولة في الحجوزات القديمة"""
    from accounts.countries import normalize_country
    TrialBooking = apps.get_model('accounts', 'TrialBooking')
    for b in TrialBooking.objects.only('id', 'country'):
        c = normalize_country(b.country)
        if c != b.country:
            TrialBooking.objects.filter(pk=b.pk).update(country=c)


class Migration(migrations.Migration):
    dependencies = [('accounts', '0006_trialbooking_alert_sent')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
