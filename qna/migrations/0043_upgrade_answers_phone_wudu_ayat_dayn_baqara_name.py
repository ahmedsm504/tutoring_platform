from django.db import migrations

# تحسين 3 إجابات عليها ظهور في جوجل: قراءة القرآن من الجوال بدون وضوء (مع حكم الجنب والحائض وجدول)،
# تقسيم آية الدين للحفظ (10 مقاطع ومواضع التشابه)، وسبب تسمية سورة البقرة


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0042_upgrade_answers_longest_verse_longest_word')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
