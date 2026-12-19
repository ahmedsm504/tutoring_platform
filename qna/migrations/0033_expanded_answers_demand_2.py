from django.db import migrations

# إجابات موسعة لسؤالين عليهم ظهور في بحث جوجل (موجودين على الموقع الحي):
# معنى الصراط المستقيم وأقوال المفسرين، وحكمة «ولا تقربوا الزنى»


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0032_expanded_answers_all')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
