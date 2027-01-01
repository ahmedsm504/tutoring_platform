from django.db import migrations

# مقالان جديدان: «كيف تقرأ الم الله في أول سورة آل عمران؟» (فتح الميم ووجها المد لحفص) وتفسير «كل يوم هو في شأن»
# (الرحمن 29). + روابط ليهم من التقاء الساكنين، وأحكام «حم ۝ عسق»، وتفسير سورة الرحمن كاملة، وتفسير «فبأي آلاء
# ربكما تكذبان». الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'iltiqa-as-sakinayn-tajweed',
    'tajweed-applied-shura-opening',
    'tafsir-surat-ar-rahman-kamila',
    'tafsir-ayah-fabiayyi-ala-i-rabbikuma',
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
    dependencies = [('blog', '0245_upgrade_wasata_anfaqtum_wasila_dhalulan')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
