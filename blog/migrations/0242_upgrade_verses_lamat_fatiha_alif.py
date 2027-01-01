from django.db import migrations

# تحسين 4 مقالات في المركز 5–14: «كم عدد آيات القرآن الكريم؟ 6236 أم 6666» (إجابة مختصرة، جدول الأعداد الستة،
# عدد الآيات برواية ورش، عدد الكلمات، أسئلة شائعة مختصرة)، «اللامات السواكن في القرآن» (إجابة مختصرة، الجدول في
# أول المقال، خلاصة حفص، وتصحيح تعليل تفخيم «هوَ الله» وعدد لامات الأمر في الحج 29)، «تفسير سورة الفاتحة»
# (إجابة مختصرة، تفسير مبسط في جدول مع جواب الحديث القدسي، نص السورة، أسئلة جديدة)، و«متى تفخم الألف ومتى ترقق»
# (إجابة مختصرة، جدول أحكام الألف، أسئلة شائعة، وتصحيح روابط /questions/ المبهمة)، مع روابط لها من مقالين قريبين.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'number-of-quran-verses-6236',
    'lamat-in-the-quran-tajweed',
    'tafsir-surat-al-fatiha-kamila',
    'alif-tafkhim-and-tarqiq',
    'surat-al-fatiha-for-kids',
    'teaching-kids-lam-shamsiyya-qamariyya-simply',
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
    dependencies = [('blog', '0241_wa_amma_bi_nimati_and_hab_lana_25_74')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
