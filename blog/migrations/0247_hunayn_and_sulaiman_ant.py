from django.db import migrations

# مقالان جديدان: تفسير «لقد نصركم الله في مواطن كثيرة ويوم حنين إذ أعجبتكم كثرتكم» (التوبة 25–27) وقصة غزوة حنين،
# و«Which Prophet Heard the Speech of the Ant?» (النمل 18–19) بالإنجليزي. + روابط ليهم من تفسير سورة التوبة كاملة،
# و«قل إن كان آباؤكم»، وسورة النمل بالإنجليزي (كاملة وللأطفال)، وفهرسي تفسير الآيات. الوصف المنشور لجوجل
# (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-at-tawbah-kamila',
    'tafsir-ayah-qul-in-kana-abaukum-wa-abnaukum',
    'surah-an-naml-for-kids-english',
    'surah-an-naml-full-tafsir-english',
    'tafsir-ayat-index-by-surah',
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
    dependencies = [('blog', '0246_alif_lam_mim_allah_kulla_yawmin_fi_shan')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
