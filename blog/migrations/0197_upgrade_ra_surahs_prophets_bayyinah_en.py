from django.db import migrations

# تحسين 3 مقالات واقفة في المركز 5–11: السور التي تنتهي بحرف الراء، والسور التي سميت بأسماء الأنبياء
# (ومعاها جواب «ما السورة التي جاءت فيها قصة نبي كاملة في موضع واحد»)، وSurah Al-Bayyinah بالإنجليزي
# (الآيات الثمانية بالإنجليزي مع النطق). إجابة مباشرة، جدول ملخص، أسئلة شائعة جديدة، تصحيح أسئلة شائعة مكسورة، روابط
# + روابط لها من تفسير سورة يوسف وتفسير سورة القمر (مع تصحيح «كلها تقريبًا») وتفسير الزلزلة بالإنجليزي.
# العنوان والرابط وتاريخ النشر زي ما هم. والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'surahs-ending-with-ra',
    'surahs-named-after-prophets',
    'surah-al-bayyinah-full-tafsir-english',
    'tafsir-surat-yusuf-kamila',
    'tafsir-surat-al-qamar-kamila',
    'surah-az-zalzalah-full-tafsir-english',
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
    dependencies = [('blog', '0196_for_you_is_your_religion_109_6')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
