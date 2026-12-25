from django.db import migrations

# مقالين جداد في «كيف تقرأ كلمة» عند حفص: «مجريها» في هود 41 (الإمالة الوحيدة) و«ءأعجمي» في فصلت 44 (التسهيل
# الوحيد المتعين). + روابط ليهم من الإمالة والتقليل، وتفسير سورة هود، والهمزتان في القراءات، ومد الفرق.
# الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'imala-and-taqlil-in-qiraat',
    'tafsir-surat-hud-kamila',
    'two-hamzas-in-qiraat',
    'madd-al-farq-aalthakarayn',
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
    dependencies = [('blog', '0197_upgrade_ra_surahs_prophets_bayyinah_en')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
