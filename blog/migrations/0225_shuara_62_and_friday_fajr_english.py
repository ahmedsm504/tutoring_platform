from django.db import migrations

# مقالان جديدان: تفسير «كلا إن معي ربي سيهدين» (الشعراء 62) و"Which Surah Is Recited in Fajr Prayer on Friday?"
# بالإنجليزي + روابط ليهم من تفسير سورة الشعراء كاملة، وتفسير «إني ذاهب إلى ربي سيهدين»، وصفحتي سورة السجدة بالإنجليزي.
# الوصف المنشور لجوجل (SearchRevision) للصفحات اللي اتعدلت بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-ash-shuara-kamila',
    'tafsir-ayah-inni-dhahibun-ila-rabbi-sayahdin',
    'surah-as-sajdah-full-tafsir-english',
    'surah-as-sajdah-for-kids-english',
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
    dependencies = [('blog', '0224_upgrade_fil_adiyat_tulhikum_hajj')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
