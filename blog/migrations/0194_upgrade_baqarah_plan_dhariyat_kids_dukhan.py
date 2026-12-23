from django.db import migrations

# تحسين 3 مقالات واقفة في المركز 7–9: خطة حفظ سورة البقرة، وسورة الذاريات للأطفال، وتفسير سورة الدخان
# (إجابة مباشرة، جدول ملخص، أسئلة شائعة جديدة، تصحيحات، روابط) + روابط لها من 5 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم. والوصف اللي اتنشر لجوجل (SearchRevision) بيفضل زي ما هو
# عشان قياس تجربة الـ snippet الشغالة مايتلخبطش.
REFRESH = [
    'surah-al-baqarah-hifz-plan',
    'surat-adh-dhariyat-for-kids',
    'tafsir-surat-ad-dukhan-kamila',
    'tafsir-surat-al-baqarah-kamila',
    'tafsir-surat-adh-dhariyat-kamila',
    'surat-at-tur-for-kids',
    'tafsir-surat-az-zukhruf-kamila',
    'tafsir-surat-al-jathiyah-kamila',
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
    dependencies = [('blog', '0193_there_is_nothing_like_unto_him')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
