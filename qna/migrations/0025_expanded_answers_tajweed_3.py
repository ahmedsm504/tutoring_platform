from django.db import migrations

# 15 إجابة موسعة جديدة في التجويد (content_seed/answers) -> الصفحات تعدّي حد MIN_WORDS وتتفتح لجوجل


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0024_expanded_answers_tajweed_2')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
