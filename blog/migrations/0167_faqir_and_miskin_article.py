from django.db import migrations

# مقال جديد: «ما الفرق بين الفقير والمسكين؟» + روابط له من مقالين قريبين
REFRESH = ['tafsir-ayah-innama-as-sadaqatu-lil-fuqara', 'najwa-private-talk-in-the-quran']


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)


class Migration(migrations.Migration):
    dependencies = [('blog', '0166_weekly_daf_rum_and_nabi_rasul')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
