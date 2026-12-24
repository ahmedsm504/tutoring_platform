from django.db import migrations

# مقال جديد بالإنجليزي: «For you is your religion, and for me is my religion» (الكافرون 109:6)
# لأن الناس بتدور بنص الآية («which surah ends with the verse...») وبتوصل لصفحة تفسير السورة كلها أو مقال الأطفال.
# + روابط له من تفسير الكافرون بالإنجليزي ومقالها للأطفال وفهرس الآيات. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'surah-al-kafirun-full-tafsir-english',
    'surah-al-kafirun-for-kids-english',
    'quran-verses-explained-english-index',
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
    dependencies = [('blog', '0195_easy_for_remembrance_and_ankabut_parable')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
