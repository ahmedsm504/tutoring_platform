from django.db import migrations

# «فمي بشوق» كان قسم في صفحة مجمعة وبيظهر في جوجل -> رجع مقال كامل على رابطه
RESTORED = ['tahzib-al-quran-fami-bishawq']
REFRESH = ['memory-science-and-hifz', 'juz-14-memorization-plan']


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    seed_articles(apps, schema_editor)
    apply_merges(apps, RESTORED, refresh=REFRESH)


class Migration(migrations.Migration):
    dependencies = [('blog', '0162_batch3_question_pages_and_madd')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
