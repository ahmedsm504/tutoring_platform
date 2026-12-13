from django.db import migrations

# مقال جديد: «حروف الصفير الثلاثة» (بدل سؤال حروف الصفير اللي بياخد ظهور في جوجل) + روابط له من مقالين قريبين
REFRESH = [
    'pronouncing-kaf-correctly',
    'istila-and-istifal-letters',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)


class Migration(migrations.Migration):
    dependencies = [('blog', '0173_weekly_sin_sad_and_tawil_articles')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
