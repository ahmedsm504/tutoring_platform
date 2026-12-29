from django.db import migrations

# مقالان جديدان: تفسير «قل يا عبادي الذين أسرفوا على أنفسهم لا تقنطوا من رحمة الله» (الزمر 53)
# و«قل اللهم فاطر السماوات والأرض عالم الغيب والشهادة» (الزمر 46). + روابط ليهم من تفسير سورة الزمر كاملة
# وتفسير «توبوا إلى الله توبة نصوحا». الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-az-zumar-kamila',
    'tafsir-ayah-tubu-ila-allah-tawbatan-nasuha',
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
    dependencies = [('blog', '0216_upgrade_talaq_kids_mim_jam_masad_qiyamah')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
