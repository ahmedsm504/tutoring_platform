from django.db import migrations

# تحسين إجابتين عليهما ظهور في جوجل (المركز 7–9): الحكمة البلاغية في «ولا تقربوا الزنى» (سؤال الاختيار من متعدد)،
# وWhat are Al-Mu'awwidhat (معنى المعوذتين والمعوذات بالإنجليزي)


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0039_upgrade_answers_dad_sadaqa_khaliq_listening')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
