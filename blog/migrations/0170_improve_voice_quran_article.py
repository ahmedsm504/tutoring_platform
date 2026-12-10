from django.db import migrations

# مقال جديد: «كيف أحسن صوتي في قراءة القرآن؟» + روابط له من مقالين قريبين
REFRESH = ['taghanni-quran-maqamat', 'recitation-speeds-tahqiq-tadwir-hadr']


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)


class Migration(migrations.Migration):
    dependencies = [('blog', '0169_remove_lips_emoji')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
