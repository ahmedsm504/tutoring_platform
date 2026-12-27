from django.db import migrations

# تحسين 5 إجابات عليها ظهور في جوجل (المركز 6–10): الصفر المستدير والمستطيل، تفخيم لام لفظ الجلالة،
# الفرق بين الإظهار الحلقي والشفوي، كيف تقرأ «لا تأمنا»، وحكم الراء في «مرصادا»


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0034_upgrade_answers_madd_raa_taa')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
