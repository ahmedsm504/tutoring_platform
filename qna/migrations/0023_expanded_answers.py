from django.db import migrations

# إجابات موسعة (content_seed/answers) -> الصفحة بتعدّي حد qna/indexing.MIN_WORDS وتتفتح لجوجل


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0022_seed_questions_wave21_22')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
