from django.db import migrations

# روابط داخلية سياقية لصفحات في المركز 4–12: سؤال الراء في «مرصادا» و«مرفقا»، درس حفظ سورة الشمس،
# أسئلة عن القرآن للأطفال، سورة الإسراء للأطفال، ورقة عمل سورة القارعة، جداول الحفظ في 4 و5 سنوات،
# جدول ختم 3 أيام، الوقف على «سلاسلا» و«قواريرا»، وطريقة حفظ سورة الرحمن.
# الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'al-aqsa-in-the-quran',
    'choosing-first-surah-for-adults',
    'four-sakt-positions-hafs',
    'hifz-goal-setting',
    'hifz-summer-intensive-adults',
    'how-to-memorize-quran-plan',
    'istila-and-istifal-letters',
    'juz-15-themes-and-summary',
    'juz-21-memorization-plan',
    'juz-26-memorization-plan',
    'juz-amma-plan-for-adults',
    'khatm-count-in-ramadan',
    'mushaf-etiquette-for-kids',
    'summer-quran-plan-kids',
    'surat-ar-rahman-for-kids',
    'surat-ash-sharh-for-kids',
    'tafsir-ayah-subhana-alladhi-asra-biabdihi',
    'tafsir-surat-al-insan-kamila',
    'tafsir-surat-al-qariah-kamila',
    'tafsir-surat-ar-rahman-kamila',
    'tafsir-surat-ash-shams-kamila',
    'tahzib-al-quran-fami-bishawq',
    'tajweed-applied-fajr-balad',
    'teaching-quran-to-siblings',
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
    dependencies = [('blog', '0238_bifadli_allah_and_faman_kana_yarju')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
