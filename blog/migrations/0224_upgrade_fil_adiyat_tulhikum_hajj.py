from django.db import migrations

# تحسين 4 مقالات (دفعة A، 30 ديسمبر 2026): «Surah Al-Fil Full Tafsir in English»، «تفسير سورة العاديات كاملة»،
# «تفسير لا تلهكم أموالكم ولا أولادكم»، و«Surahs Al-Hajj to An-Nur» (معنى سورة الحج).
# إجابة مباشرة بعد المقدمة، جداول ملخصة، عناوين بصيغة بحث الناس، أسئلة شائعة جديدة، تصحيحات، وروابط التجويد
# والفيديو، وروابط سياقية لها من 6 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'surah-al-fil-full-tafsir-english',
    'tafsir-surat-al-adiyat-kamila',
    'tafsir-ayah-la-tulhikum-amwalukum-wa-la-awladukum',
    'surah-al-hajj-meaning-english',
    'surah-quraysh-full-tafsir-english',
    'surah-al-fil-for-kids-english',
    'tafsir-surat-az-zalzalah-kamila',
    'shukr-gratitude-in-the-quran',
    'tafsir-surat-at-takathur-kamila',
    'surah-al-hajj-full-tafsir-english',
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
    dependencies = [('blog', '0223_upgrade_idgham_muzzammil_anfal_taa')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
