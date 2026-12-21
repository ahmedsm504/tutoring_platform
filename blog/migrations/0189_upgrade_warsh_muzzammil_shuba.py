from django.db import migrations

# تحسين 3 مقالات واقفة في المركز 8–10: الفرق بين حفص وورش، وتفسير سورة المزمل، ورواية شعبة عن عاصم
# (إجابة مباشرة، جدول ملخص، أسئلة شائعة جديدة، تصحيحات، روابط) + روابط لها من 3 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم، ولو للمقال وصف منشور في تجربة SearchRevision بيفضل زي ما هو.
REFRESH = [
    'hafs-and-warsh-differences',
    'tafsir-surat-al-muzzammil-kamila',
    'shuba-and-hafs-differences',
    'naql-harakat-al-hamz',
    'tafsir-ayah-nashiat-al-layl',
    'four-sakt-positions-hafs',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges
    from django.core.cache import cache
    Post = apps.get_model('blog', 'Post')
    Revision = apps.get_model('blog', 'SearchRevision')
    live = dict(Revision.objects.filter(post__slug__in=REFRESH).values_list('post_id', 'post__meta_description'))
    apply_merges(apps, [], refresh=REFRESH)
    for pk, meta in live.items():
        Post.objects.filter(pk=pk).update(meta_description=meta)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0188_upgrade_faqir_abasa_alaq')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
