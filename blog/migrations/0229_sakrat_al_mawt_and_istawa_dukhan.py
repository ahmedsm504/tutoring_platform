from django.db import migrations

# مقالان جديدان: تفسير «وجاءت سكرة الموت بالحق» (ق 19) و«ثم استوى إلى السماء وهي دخان» (فصلت 11)
# + روابط ليهم من تفسير سورة ق، و«إنك ميت وإنهم ميتون»، وتفسير سورة فصلت، وسورة فصلت للأطفال.
# الوصف المنشور لجوجل (SearchRevision) للصفحات اللي اتعدلت بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-qaf-kamila',
    'tafsir-ayah-innaka-mayyitun-wa-innahum-mayyitun',
    'tafsir-surat-fussilat-kamila',
    'surat-fussilat-for-kids',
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
    dependencies = [('blog', '0228_ya_ayyuha_madd_muttasil_munfasil')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
