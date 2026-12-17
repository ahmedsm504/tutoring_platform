from django.db import migrations

# إجابات موسعة (300+ كلمة) لباقي أسئلة الأسئلة والأجوبة، بروابط داخلية لمقالات وأدوات
# -> تعدّي MIN_WORDS وتتفتح لجوجل وبينج


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0031_expanded_answers_tajweed_8')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
