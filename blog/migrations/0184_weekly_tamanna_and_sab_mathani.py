from django.db import migrations

# مقالين جديدين: «لا تأمنا» في سورة يوسف (الإشمام والروم) و«ما معنى السبع المثاني» + روابط لهم من مقالات قريبة
REFRESH = [
    'four-sakt-positions-hafs',
    'izhar-yasin-nun-hafs',
    'umm-al-kitab-meaning',
    'tafsir-surat-al-hijr-kamila',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    from django.core.cache import cache
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0183_word_study_articles')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
