from django.db import migrations

# 15 إجابة موسعة جديدة في التجويد (مواضع حفص الخاصة: يلهث ذلك، ضعف، آتان، أيه، سلاسلا، نجي، لكنا، يخصمون،
# مالك، الإظهار المطلق، ها أنتم، الجيم الفصيحة، آمين، قلقلة الفاتحة، القراءة السرية) -> تعدّي MIN_WORDS وتتفتح لجوجل


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0027_expanded_answers_tajweed_5')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
