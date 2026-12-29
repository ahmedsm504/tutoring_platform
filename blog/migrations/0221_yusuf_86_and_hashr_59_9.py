from django.db import migrations

# مقالان جديدان: تفسير «إنما أشكو بثي وحزني إلى الله» (يوسف 86) و"They Prefer Others over Themselves" (الحشر 59:9)
# بالإنجليزي + روابط ليهم من تفسير سورة يوسف (الصفحتين) وSurah Al-Hashr Full Tafsir وصفحة 59:9 القديمة.
# الروابط القديمة المدموجة للآيتين بقت بتحول للمقالين الجداد. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-yusuf-kamila',
    'tafsir-surat-yusuf',
    'surah-al-hashr-full-tafsir-english',
    'kullu-man-alayha-fan-meaning-english',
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
    dependencies = [('blog', '0220_upgrade_sharh_kids_infitar_takwir')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
