from django.db import migrations

# روابط داخلية سياقية لصفحات في المركز 4–12: سور العصر والممتحنة ويس والدخان والمنافقون والنحل للأطفال،
# حفظ صفحة يوميًا، وأسئلة تفخيم الراء والوقف على التاء المربوطة و«يلهث ذلك».
# الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'hifz-for-university-students',
    'hifz-plan-for-employees',
    'idgham-kamil-and-naqis',
    'idgham-mutajanisayn',
    'juz-14-themes-and-summary',
    'juz-22-themes-and-summary',
    'juz-25-themes-and-summary',
    'juz-qad-samia-plan',
    'kids-and-time-surat-al-asr',
    'learn-quran-reading-adults',
    'mushaf-symbols-explained',
    'raa-two-ways-hafs',
    'surahs-ending-with-ra',
    'surat-al-hijr-for-kids',
    'tafsir-surat-ad-dukhan-kamila',
    'tafsir-surat-al-asr-kamila',
    'tafsir-surat-al-mumtahanah-kamila',
    'tafsir-surat-al-munafiqun-kamila',
    'tafsir-surat-an-nahl-kamila',
    'tafsir-surat-as-saff',
    'tafsir-surat-ya-sin-kamila',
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
    dependencies = [('blog', '0229_sakrat_al_mawt_and_istawa_dukhan')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
