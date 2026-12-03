from django.db import migrations

# مقال جديد: علامات الوقف في المصحف ومعانيها (السؤال بتاعه بقى 301 للمقال)
# + روابط له من «علامات الضبط في المصحف» و«الوقف القبيح»
REFRESH = ['mushaf-symbols-explained', 'bad-waqf-examples-quran']


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)


class Migration(migrations.Migration):
    dependencies = [('blog', '0163_restore_fami_bishawq')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
