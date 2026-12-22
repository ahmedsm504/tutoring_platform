from django.db import migrations

# تحسين 3 مقالات تفسير واقفة في المركز 9–11: سور البروج والجن والكوثر
# (إجابة مباشرة، جدول ملخص، أسئلة شائعة جديدة، تصحيحات، روابط لصفحات أحكام التجويد) + روابط لها من 5 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم. والوصف اللي اتنشر لجوجل (SearchRevision) بيفضل زي ما هو
# عشان قياس تجربة الـ snippet الشغالة مايتلخبطش.
REFRESH = [
    'tafsir-surat-al-buruj-kamila',
    'tafsir-surat-al-jinn-kamila',
    'tafsir-surat-al-kawthar-kamila',
    'ghulam-and-king-story-for-kids',
    'tafsir-surat-at-tariq-kamila',
    'tafsir-ayah-wa-allawi-istaqamu-ala-at-tariqa',
    'tafsir-surat-al-maun-kamila',
    'tafsir-surat-al-kafirun-kamila',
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
    dependencies = [('blog', '0191_hunafa_and_sabbih_isma_rabbika')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
