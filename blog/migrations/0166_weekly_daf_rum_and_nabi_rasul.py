from django.db import migrations

# مقالان جديدان: «ضعف» في سورة الروم (الفتح والضم لحفص) و«ما الفرق بين النبي والرسول؟»
# + روابط لهما من مقالات قريبة
REFRESH = ['izhar-yasin-nun-hafs', 'shuba-and-hafs-differences',
           'tafsir-ayah-khatam-an-nabiyyin', 'surahs-named-after-prophets']


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)


class Migration(migrations.Migration):
    dependencies = [('blog', '0165_shorten_english_juz_metas')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
