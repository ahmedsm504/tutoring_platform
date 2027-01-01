from django.db import migrations

# تحسين 4 مقالات في المركز 6–13 (دفعة C): «الشدة والرخاوة والتوسط» (حروف الرخاوة وجمعها في بيت الجزرية)،
# «سورة الطور للأطفال» (تفسير مختصر وجدول المقاطع وترتيب الدروس بترتيب الآيات)، «أحكام النون الساكنة والتنوين»
# (جواب مباشر وجدول بعلامات المصحف وأمثلة لكل حكم من جزء عم)، و«هاء الكناية في القراءات» (مذهب التفصيل).
# + روابط لها من مقالات قريبة بنص البحث الرئيسي. العنوان والرابط وتاريخ النشر زي ما هم،
# والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'shidda-rakhawa-letters',
    'surat-at-tur-for-kids',
    'noon-sakinah-tanween-rules',
    'haa-al-kinaya-in-qiraat',
    'safir-letters-sad-zay-sin',
    'makharij-al-huruf',
    'tafsir-surat-at-tur-kamila',
    'surat-an-najm-for-kids',
    'tajweed-applied-surat-abasa',
    'izhar-yasin-nun-hafs',
    'rawm-ishmam-waqf-guide',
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
    dependencies = [('blog', '0248_boost_links_juz6_juz12_manners_quraysh')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
