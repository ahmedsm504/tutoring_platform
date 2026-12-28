from django.db import migrations

# مقالين جداد: تفسير «وعلى الثلاثة الذين خلفوا حتى إذا ضاقت عليهم الأرض بما رحبت» (التوبة 118) وتفسير
# «فسيكفيكهم الله وهو السميع العليم» (البقرة 137). + روابط ليهم من تفسير التوبة كاملة والصفحة المجمعة للأنفال
# (قسم «وكونوا مع الصادقين») ومقال اسم الله الكافي. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-at-tawbah-kamila',
    'tafsir-surat-al-anfal',
    'allah-name-al-jabbar-meaning',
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
    dependencies = [('blog', '0211_upgrade_haa_kinaya_badal_ghunnah_balad')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
