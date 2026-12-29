from django.db import migrations

# تحسين 3 مقالات في المركز 9–13: «تفسير سورة الشرح للأطفال» (صفحة سور الشرح إلى الهمزة للأطفال)،
# و«تفسير سورة الانفطار كاملة»، و«تفسير سورة التكوير كاملة».
# إجابة مباشرة بعد المقدمة، جدول ملخص ومعاني الكلمات، أسئلة شائعة بصيغة بحث الناس، تصحيحات، وروابط التجويد
# والفيديو، وروابط لها من مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'surat-ash-sharh-for-kids',
    'tafsir-surat-al-infitar-kamila',
    'tafsir-surat-at-takwir-kamila',
    'tafsir-surat-ash-sharh-kamila',
    'tafsir-surat-al-humazah-kamila',
    'tafsir-surat-al-inshiqaq-kamila',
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
    dependencies = [('blog', '0219_upgrade_zina_fatir2_kahf10_hujurat12')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
