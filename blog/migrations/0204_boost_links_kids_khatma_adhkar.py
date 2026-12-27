from django.db import migrations

# روابط داخلية سياقية لصفحات قريبة من المراكز الأولى في جوجل: جداول ختم القرآن في 7 و10 أيام، وأسئلة الأطفال
# للطباعة، ووصايا لقمان للأطفال، وشرح سور الحشر والقمر والبقرة والطلاق والرحمن للأطفال، وأذكار المساء بالعداد.
# رابط واحد جديد في كل مقال مصدر. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tahzib-al-quran-fami-bishawq',
    'quran-at-work',
    'khatm-count-in-ramadan',
    'quran-revision-system',
    'family-quran-quiz-for-kids',
    'kids-quran-circle-with-cousins',
    'tafsir-surat-luqman-kamila',
    'surat-luqman-for-kids',
    'tafsir-surat-al-hashr-kamila',
    'surat-al-mumtahina-for-kids',
    'tafsir-surat-al-qamar-kamila',
    'surat-an-najm-for-kids',
    'animals-in-quran-for-kids',
    'juz-1-themes-and-summary',
    'al-muawwidhat-meaning-and-virtues',
    'tafsir-ayah-wadhkur-rabbaka-fi-nafsika',
    'ayat-al-sakinah',
    'tafsir-surat-at-talaq-kamila',
    'surat-at-taghabun-for-kids',
    'tafsir-surat-ar-rahman-kamila',
    'surat-al-waqia-for-kids',
    'surat-al-qamar-for-kids',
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
    dependencies = [('blog', '0203_wa_idha_saalaka_and_zahara_al_fasad')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
