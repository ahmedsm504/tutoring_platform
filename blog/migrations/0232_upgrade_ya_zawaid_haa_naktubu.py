from django.db import migrations

# تحسين 3 مقالات في المركز 6–13 (30 ديسمبر، مساءً): ياءات الزوائد عند حفص (إجابة مختصرة، جدول الحكم،
# جدول أشهر المواضع وصلًا ووقفًا، و«أتمدونن» في آية النمل نفسها)، Ḥa (ح) vs Ha (ه) (إجابة مختصرة، جدول مقارنة،
# الهاء الأخيرة والتاء المربوطة عند الوقف، وتصحيح حاء «الحمد» وأمثلة العاديات والفلق)، وتفسير «ونكتب ما قدموا
# وآثارهم... وكل شيء أحصيناه في إمام مبين» (إجابة مختصرة، جدول، الإمام المبين، رواية الترمذي في بني سلمة، وحذف
# القوائم المكررة)، مع روابط لها من 4 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'ya-zawaid-hafs-atani',
    'haa-vs-ha-english',
    'tafsir-ayah-naktubu-ma-qaddamu-wa-atharahum',
    'hafs-and-warsh-differences',
    'letter-ayn-pronunciation-english',
    'taa-marbuta-maftuha-english',
    'tafsir-surat-an-naba-kamila',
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
    dependencies = [('blog', '0231_upgrade_baqarah_plan_qalun_hafiza_takathur')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
