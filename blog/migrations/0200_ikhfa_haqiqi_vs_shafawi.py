from django.db import migrations

# مقال جديد: الفرق بين الإخفاء الحقيقي والإخفاء الشفوي (بدل سؤال الفرق بينهما). + روابط ليه من أحكام النون
# الساكنة والتنوين وأحكام الميم الساكنة. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'noon-sakinah-tanween-rules',
    'meem-sakinah-rules',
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
    dependencies = [('blog', '0199_ihdina_sirat_and_atoms_weight')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
