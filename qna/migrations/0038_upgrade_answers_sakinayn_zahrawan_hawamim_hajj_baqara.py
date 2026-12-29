from django.db import migrations

# تحسين 5 إجابات عليها ظهور في جوجل (المركز 8–11): التقاء الساكنين في كلمتين، الزهراوان، التفريق بين
# سور الحواميم، سجدتا التلاوة في سورة الحج، وقراءة سورة البقرة في البيت


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0037_upgrade_answers_jabbar_lin_iwad_taifa_jeem')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
