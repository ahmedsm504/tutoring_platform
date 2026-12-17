from django.db import migrations

# 10 مقالات إنجليزية مرجعية (أدعية القرآن، آية الكرسي، آية النور، آخر البقرة، الأنبياء، آيات السجدة، الصبر، الوالدين، المغفرة، النساء)
# بتتشارك وتتقتبس بسهولة -> روابط خارجية للموقع


def run(apps, schema_editor):
    from content_seed.seeding import seed_articles
    from django.core.cache import cache
    seed_articles(apps, schema_editor)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0181_shidda_rakhawa_article')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
