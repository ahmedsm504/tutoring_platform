from django.db import migrations

# تحسين 3 إجابات عليها ظهور في جوجل (المركز 6–10): حكم «يلهث ذلك» و«اركب معنا» عند حفص،
# السور التي نزلت كاملة مرة واحدة، والتنوين إذا جاء بعده همزة وصل («نوح ابنه»)


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0040_upgrade_answers_la_taqrabu_zina_muawwidhat')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
