from django.db import migrations

# تصحيح «7 آية» إلى «7 آيات» في مقال فهرس التفسير
REFRESH = ['tafsir-surahs-index']


def run(apps, schema_editor):
    from content_seed.seeding import refresh_articles
    from django.core.cache import cache
    refresh_articles(apps, REFRESH)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0184_weekly_tamanna_and_sab_mathani')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
