from django.db import migrations

# تحسين 3 مقالات في المركز 8–14 (31 ديسمبر): «يؤتي الحكمة من يشاء» (إجابة مختصرة، جدول، أسئلة: في أي سورة؟
# هل الحكمة هي النبوة؟ «يذكر» و«يتذكر»)، «وقضى ربك ألا تعبدوا إلا إياه وبالوالدين إحسانا» (إجابة مختصرة، جدول،
# معنى «وقضى»، والآية 25)، وحفظ الجزأين 24 و25 (قسم جديد: متشابهات الجزء الرابع والعشرين في 10 مواضع، وأسئلة شائعة،
# وتصحيح روابط /questions/ المبهمة)، مع روابط لها من 4 مقالات، وتصحيح عدد مواضع «يجادلون في آيات الله» في تفسير غافر.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-yuti-al-hikmata-man-yasha',
    'tafsir-ayah-wakhfid-lahuma-janah-adh-dhull',
    'juz-24-memorization-plan',
    'tafsir-ayah-ataina-luqmana-al-hikma',
    'surat-al-isra-for-kids',
    'tafsir-surat-ghafir-kamila',
    'mutashabihat-lafziyya-dabt',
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
    dependencies = [('blog', '0236_upgrade_kafi_qaf_kaf_yunfiq_bukhl')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
