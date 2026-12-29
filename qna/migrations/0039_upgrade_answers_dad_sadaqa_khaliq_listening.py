from django.db import migrations

# تحسين 4 إجابات عليها ظهور في جوجل (المركز 8–12): نطق حرف الضاد، حكم قول «صدق الله العظيم» بعد القراءة،
# الفرق بين الخالق والبارئ والمصور، وتشغيل القرآن أثناء المذاكرة والعمل


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0038_upgrade_answers_sakinayn_zahrawan_hawamim_hajj_baqara')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
