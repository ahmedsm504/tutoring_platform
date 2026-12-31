from django.db import migrations

# مقال جديد (تجويد): «مد اللين في التجويد: تعريفه وأمثلته وكم حركة يمد عند الوقف برواية حفص». بيحل محل سؤال
# الموقع «ما هو مد اللين وكم أمده» (question_redirects.json). + روابط ليه من أنواع المدود وتفسير سورة قريش.
# الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'madd-types-tajweed',
    'tafsir-surat-quraysh-kamila',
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
    dependencies = [('blog', '0234_qarun_story_and_inna_fi_khalq_as_samawat')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
