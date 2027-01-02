from django.db import migrations

# روابط داخلية سياقية لصفحات في المركز 4–12: كورس التجويد المجاني بالإنجليزي، سورة الجاثية وسورة الفتح للأطفال،
# أسئلة عن الصلاة للأطفال، حفظ سورة الجن بسهولة، الأربعين النووية للأطفال وحديث بني الإسلام على خمس،
# أسئلة الحج وعيد الأضحى للأطفال، Quran in a year planner، وخطة حفظ سورة الأنفال.
# الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'finish-quran-in-ramadan-english',
    'friendship-lessons-for-kids',
    'ismail-and-kaaba-story-for-kids',
    'juz-9-memorization-plan',
    'kids-family-ties-from-quran',
    'learn-tajweed-roadmap-english',
    'prepare-for-ramadan-shaban-english',
    'surat-ad-dukhan-for-kids',
    'surat-al-ankabut-for-kids',
    'surat-al-hajj-for-kids',
    'surat-al-muminun-for-kids',
    'surat-ash-sharh-for-kids',
    'surat-muhammad-for-kids',
    'tafsir-ayah-anzala-as-sakinata-fi-qulub',
    'tafsir-ayah-inna-ad-dina-indallah',
    'tafsir-surat-al-anfal-kamila',
    'tafsir-surat-al-fath-kamila',
    'tafsir-surat-al-jathiyah-kamila',
    'tafsir-surat-al-jinn-kamila',
    'tajweed-applied-surat-al-jinn',
    'tajweed-checklist-before-ramadan-english',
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
    dependencies = [('blog', '0254_la_tahzan_and_salamun_ala_nuh')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
