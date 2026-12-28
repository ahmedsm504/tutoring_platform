from django.db import migrations

# روابط داخلية جديدة (boost) لصفحات قريبة من المراكز الأولى في جوجل: سور الحديد والنجم والواقعة والمجادلة للأطفال،
# وجدول ختم القرآن في 15 يوم، وأسئلة الأنبياء والسيرة للأطفال، وثلاثة أسئلة تجويد (البدل والمتصل، الصفر المستدير
# والمستطيل، العارض للسكون). رابط واحد جديد في كل مقال مصدر. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-al-hadid-kamila',
    'surat-al-mujadila-for-kids',
    'horses-in-the-quran',
    'after-completing-hifz',
    'choosing-first-surah-for-adults',
    'tafsir-surat-an-najm-kamila',
    'surat-at-tur-for-kids',
    'hud-story-for-kids',
    'adam-story-for-kids',
    'musa-story-for-kids',
    'ashab-al-fil-story-for-kids',
    'hijra-to-abyssinia-story-for-kids',
    'tajweed-applied-surat-an-naziat',
    'tafsir-surat-al-asr-kamila',
    'tafsir-surat-al-waqia-kamila',
    'surat-al-hadid-for-kids',
    'mushaf-symbols-explained',
    'uthmani-script-introduction',
    'common-mistakes-surat-al-fatiha',
    'ihdina-as-sirat-al-mustaqim-tafsir',
    'tafsir-surat-at-tin-kamila',
    'tafsir-surat-al-mujadilah-kamila',
    'surat-al-hashr-for-kids',
]


def run(apps, schema_editor):
    from content_seed.seeding import apply_merges, seed_articles
    from django.core.cache import cache
    Post = apps.get_model('blog', 'Post')
    Revision = apps.get_model('blog', 'SearchRevision')
    live = dict(Revision.objects.filter(post__slug__in=REFRESH).values_list('post_id', 'post__meta_description'))
    seed_articles(apps, schema_editor)
    apply_merges(apps, [], refresh=REFRESH)
    for pk, meta in live.items():
        Post.objects.filter(pk=pk).update(meta_description=meta)
    cache.delete('blog:indexable-ids:v2')


class Migration(migrations.Migration):
    dependencies = [('blog', '0212_hatta_idha_daqat_and_fasayakfikahum')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
