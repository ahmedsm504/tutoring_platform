from django.db import migrations

# مقالان جديدان: تفسير «وأما بنعمة ربك فحدث» (الضحى 11) و Quran 25:74 «Rabbana hab lana min azwajina» بالإنجليزي.
# الرابطان المدمجان القديمان tafsir-ayah-wa-amma-bi-nimati-rabbik و hab-lana-min-azwajina-meaning-english بقوا
# يحولوا للمقالين الجديدين. + روابط ليهم من تفسير الضحى الكاملة، وتفسير الفرقان بالإنجليزي، وأدعية القرآن،
# وفهرسي تفسير الآيات (عربي وإنجليزي). الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-ad-duha-kamila',
    'tafsir-ayat-index-by-surah',
    'surah-al-furqan-full-tafsir-english',
    'quranic-duas-with-meaning-english',
    'quran-verses-explained-english-index',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    from django.core.cache import cache
    Post = apps.get_model('blog', 'Post')
    Revision = apps.get_model('blog', 'SearchRevision')
    live = dict(Revision.objects.filter(post__slug__in=REFRESH).values_list('post_id', 'post__meta_description'))
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)
    for pk, meta in live.items():
        Post.objects.filter(pk=pk).update(meta_description=meta)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0240_wa_tilka_al_ayyamu_nudawiluha')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
