from django.db import migrations

# تحسين 5 إجابات عليها ظهور في جوجل (المركز 6–8): كم حركة المد العارض للسكون، نوع المد في «آمنوا»،
# الوقف على التاء المربوطة، تفخيم الراء وترقيقها، ونوع المد في «يا أيها»


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0033_expanded_answers_demand_2')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
