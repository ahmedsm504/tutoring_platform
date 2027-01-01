from django.db import migrations

# تحسين 3 مقالات في المركز 9–14 (اللي فاتت عليها 45 يوم من غير تعديل): «وأوحينا إلى أم موسى أن أرضعيه»
# (إجابة مختصرة، جدول، الجمع بين «فألقيه في اليم» في القصص و«اقذفيه في التابوت» في طه، أسئلة «ولا تخافي» عن إيه،
# وحذف القوائم المكررة)، «ورضوان من الله أكبر» (إجابة مختصرة، جدول، أسباب الرضوان بأحاديث صحيحة بدل دعاء مش ثابت،
# أسئلة جديدة)، وJuz 19 in English (start/end وPara 19 وعدد الآيات والصفحات، وتصحيح موضع الحزب 38)،
# مع روابط لها من موسى في القرآن وتفسير التوبة كاملة وتفسير الفرقان والشعراء بالإنجليزي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-wa-awhayna-ila-ummi-musa',
    'tafsir-ayah-wa-ridwanun-mina-allahi-akbar',
    'juz-19-of-the-quran-summary-english',
    'musa-in-the-quran',
    'tafsir-surat-at-tawbah-kamila',
    'surah-al-furqan-full-tafsir-english',
    'surah-ash-shuara-full-tafsir-english',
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
    dependencies = [('blog', '0242_upgrade_verses_lamat_fatiha_alif')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
