from django.db import migrations

# تحسين 4 مقالات (دفعة C، 31 ديسمبر): «وأعدوا لهم ما استطعتم من قوة ومن رباط الخيل» (إجابة مختصرة، جدول، سبب النزول،
# رباط الخيل في القرآن، من «آخرين من دونهم»)، «فخلف من بعدهم خلف أضاعوا الصلاة» (إجابة مختصرة، جدول، أقوال السلف في
# الإضاعة ومعنى الغي، دمج القوائم المكررة)، «الأخلاء يومئذ بعضهم لبعض عدو إلا المتقين» (إجابة مختصرة، جدول، معايير
# اختيار الصديق في جدول)، وJuz 4 / Para 4 in English (بداية ونهاية الجزء، أرباعه الثمانية، أسئلة جديدة)،
# مع روابط لها من 4 مقالات قريبة. العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل.
REFRESH = [
    'tafsir-ayah-wa-aiddu-lahum-ma-istatatum',
    'tafsir-ayah-fakhalafa-min-badihim-khalfun',
    'tafsir-ayah-al-akhillau-yawmaidhin',
    'juz-4-of-the-quran-summary-english',
    'tafsir-surat-al-anfal-kamila',
    'tafsir-ayah-aqim-as-salata-li-dhikri',
    'tafsir-ayah-ittakhadha-ibrahima-khalila',
    'surah-al-imran-full-tafsir-english',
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
    dependencies = [('blog', '0239_boost_links_marsad_shams_isra_hifz')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
