from django.db import migrations

# تحسين 5 إجابات عليها ظهور في جوجل (المركز 8–11): معنى اسم الله الجبار، مد اللين وأمثلته، الوقف على المنون
# المنصوب والتاء المربوطة، حكم التاء في «قالت طائفة»، والقراءة بالجيم القاهرية


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0036_upgrade_answers_nida_salasila_khatm_tabarak_wayl')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
