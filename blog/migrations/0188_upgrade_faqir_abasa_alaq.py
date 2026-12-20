from django.db import migrations

# تحسين 3 مقالات واقفة في المركز 7–11: دعاء «رب إني لما أنزلت إلي من خير فقير»، وتفسير سورتي عبس والعلق
# (إجابة مباشرة، جدول ملخص، أسئلة شائعة جديدة، تصحيحات، روابط) + روابط لها من 4 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم. والوصف اللي اتنشر لجوجل في 0179 (SearchRevision) بيفضل زي ما هو
# عشان قياس تجربة الـ snippet الشغالة مايتلخبطش.
REFRESH = [
    'tafsir-ayah-rabbi-inni-lima-anzalta-ilayya-faqir',
    'tafsir-surat-abasa-kamila',
    'tafsir-surat-al-alaq-kamila',
    'musa-in-the-quran',
    'faqir-and-miskin-difference',
    'tafsir-surat-an-naziat-kamila',
    'first-revelation-story',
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
    dependencies = [('blog', '0187_only_woman_named_in_quran')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
