from django.db import migrations

# تحسين 3 مقالات في المركز 7–8: حروف الاستعلاء والاستفال، مد الفرق ومد التمكين، ولماذا سمي يونس ذا النون.
# إجابة مباشرة وجدول ملخص في أول المقال، أسئلة شائعة جديدة، تصحيحات (بيت الجزرية «وسبع علو خص ضغط قظ حصر»،
# استثناء «فرق» في الراء، مراتب القاف في الفلق، وقف «حييتم»، عدد مواضع مد الفرق في سورة يونس، وإرسال يونس لقومه)،
# وروابط (تجويد الفاتحة والفلق ويونس، جداول المدود، تفسير القلم، الصافات للأطفال) + روابط لها من 5 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'istila-and-istifal-letters',
    'madd-farq-and-tamkin',
    'why-yunus-called-dhun-nun',
    'raa-two-ways-hafs',
    'qalqalah-rules',
    'tajweed-applied-yunus-62-64',
    'tafsir-surat-as-saffat-kamila',
    'surat-as-saffat-for-kids',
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
    dependencies = [('blog', '0205_upgrade_madd_wasl_juz_amma_30_juz_en')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
