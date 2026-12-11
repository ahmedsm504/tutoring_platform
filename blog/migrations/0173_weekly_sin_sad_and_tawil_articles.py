from django.db import migrations

# مقالين جداد: «كيف تقرأ يبصط وبصطة والمصيطرون؟» و«ما الفرق بين التفسير والتأويل؟» + روابط لهم من مقالات قريبة
REFRESH = [
    'daf-surat-ar-rum-hafs',
    'qiraa-riwaya-tariq-difference',
    'tafsir-ar-razi-introduction',
    'adwa-al-bayan-introduction',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)


class Migration(migrations.Migration):
    dependencies = [('blog', '0172_top_pages_titles_answers_links')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
