from django.db import migrations

# 15 إجابة تجويد موسعة (عليه الله وأنسانيه، فيه مهانا، أرجه وفألقه، عين في كهيعص، ءأعجمي، نخلقكم، أحطت وبسطت،
# نوح ابنه، الميم قبل الفاء والواو، قل ادعوا، الوقف على كلا، الصلوة والزكوة، الضاد والظاء، فويل للمصلين، ارجعي)
# -> تعدّي MIN_WORDS وتتفتح لجوجل


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0030_expanded_answers_demand_1')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
