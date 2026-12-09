from django.db import migrations

# 15 إجابة موسعة جديدة في التجويد (الم الله، طسم، الإدغام الكبير، الظنونا، يا أيها، غنة الإخفاء، مصر والقطر،
# مجريها، مط الحركات، العين الساكنة، مراتب التفخيم، الهمزة الساكنة، من راق، ألف أنا، محظورا ومحذورا) -> تعدّي MIN_WORDS وتتفتح لجوجل


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0028_expanded_answers_tajweed_6')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
