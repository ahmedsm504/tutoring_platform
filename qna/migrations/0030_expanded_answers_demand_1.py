from django.db import migrations

# 15 إجابة موسعة لأسئلة ليها ظهور في بحث جوجل (المكي والمدني، يا أيها الذين آمنوا، الجبار، مريم، وجه يوميًا،
# جزء تبارك، قالت طائفة، سجدتا الحج، الخالق البارئ المصور، سورة الإنسان، القراءة مستلقيًا، صدق الله العظيم،
# سور الحمد لله، الجزء والحزب والربع، الإخفاء الشفوي والإقلاب) -> تعدّي MIN_WORDS وتتفتح لجوجل


def run(apps, schema_editor):
    from content_seed.seeding import apply_answer_files
    apply_answer_files(apps, schema_editor)


class Migration(migrations.Migration):
    dependencies = [('qna', '0029_expanded_answers_tajweed_7')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
