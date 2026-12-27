from django.db import migrations

# تحسين 5 إجابات عليها ظهور في جوجل (المركز 6–10): نداء «يا أيها الذين آمنوا» في البقرة، الوقف على سلاسلا
# وقواريرا عند حفص، متى أختم إذا حفظت وجهًا أو وجهين، جزء تبارك كم صفحة، وحكم الوقف على «فويل للمصلين»


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0035_upgrade_answers_sifr_lam_izhar_tamanna_marsad')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
