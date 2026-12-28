from django.db import migrations

# تحسين 3 مقالات في المركز 5–13: «يا أيها المدثر قم فأنذر وربك فكبر وثيابك فطهر»،
# «محمد رسول الله والذين معه أشداء على الكفار رحماء بينهم»، و«الله لطيف بعباده يرزق من يشاء وهو القوي العزيز».
# إجابة مباشرة وجدول ملخص، عناوين بصيغة بحث الناس، أسئلة شائعة جديدة («والذين آمنوا معه»؟، هل الآية دعاء للرزق؟،
# معنى «وربك فكبر وثيابك فطهر»)، تصحيح ترقيم الأوامر وتنبيهات تجويد (الابتداء بـ«محمد»، لام الجلالة عند الوصل)،
# حذف القوائم المكررة، روابط تفسير السور كاملة وتجويدها، وروابط لها من تفسير المدثر والفتح والشورى كاملة.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-ya-ayyuha-al-muddaththir',
    'tafsir-ayah-muhammadun-rasulu-allah-walladhina',
    'tafsir-ayah-allahu-latifun-bi-ibadih',
    'tafsir-surat-al-muddaththir-kamila',
    'tafsir-surat-al-fath-kamila',
    'tafsir-surat-ash-shura-kamila',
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
    dependencies = [('blog', '0208_wa_in_yakad_and_mithqala_dharra')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
