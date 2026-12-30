from django.db import migrations

# تحسين 4 مقالات: «أم الكتاب»، «السورة التي جاءت فيها قصة نبي كاملة في موضع واحد»، «ماليه هلك» عند حفص،
# و«رواية الدوري عن أبي عمرو». إجابة مباشرة بعد المقدمة، عناوين بصيغة أسئلة الناس، جداول، أسئلة شائعة جديدة،
# تصحيح (السوسي له قصر المنفصل فقط من الشاطبية) وحذف المكرر، روابط التجويد والفيديو،
# وروابط سياقية لها من 4 مقالات قريبة بنص البحث الأساسي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'umm-al-kitab-meaning',
    'surahs-named-after-prophets',
    'maliyah-halak',
    'duri-abu-amr-riwaya-usul',
    'common-mistakes-surat-al-fatiha',
    'surat-yusuf-for-kids',
    'four-sakt-positions-hafs',
    'imala-and-taqlil-in-qiraat',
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
    dependencies = [('blog', '0226_upgrade_friday_faqir_lahn')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
