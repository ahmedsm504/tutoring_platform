from django.db import migrations

# تحسين إجابتين عليهما ظهور في جوجل (المركز 18–19): أطول آية في القرآن (بالإنجليزية)
# وأطول كلمة في القرآن، مع جداول مقارنة وتصحيح حكم الواو في «فأسقيناكموه» عند حفص


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0041_upgrade_answers_yalhath_nuzul_tanween_wasl')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
