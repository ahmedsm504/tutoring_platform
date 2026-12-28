from django.db import migrations

# تحسين 4 مقالات في المركز 6–9: «هاء الكناية عند حفص»، «نوع المد في كلمة آمنوا (مد البدل)»، «مراتب الغنة الخمسة»،
# و«Surah Al-Balad in English». إجابة مباشرة بعد المقدمة وجدول ملخص، عناوين بصيغة بحث الناس (استثناءات هاء الكناية،
# أنواع الهاءات، نوع المد في آمنوا وحكم واوها الأخيرة، أمثلة البدل من جزء عم بمواضعها، ما يخص حفص في مراتب الغنة)،
# أسئلة شائعة جديدة، تصحيح «يرضه لكم» (ضم بلا صلة لا اختلاس) وتفخيم الغنة في المشدد، حذف التكرار،
# وروابط التجويد للسور والفيديو، وروابط لها من مقالات قريبة بنص البحث الرئيسي.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'ha-al-kinaya-rules',
    'madd-al-badal',
    'ghunnah-five-levels',
    'surah-al-balad-full-tafsir-english',
    'haa-al-kinaya-in-qiraat',
    'small-letters-in-mushaf',
    'madd-al-farq-aalthakarayn',
    'usul-and-farsh-in-qiraat',
    'noon-sakinah-tanween-rules',
    'meem-ikhfa-lips-gap',
    'surah-ash-shams-full-tafsir-english',
    'surah-al-fajr-full-tafsir-english',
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
    dependencies = [('blog', '0210_upgrade_nasr_fabiayyi_adiyat')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
