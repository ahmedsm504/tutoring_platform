from django.db import migrations

# تحسين 4 مقالات في المركز 5–11 (دفعة C): «الفرق بين الإدغام بغنة والإدغام بغير غنة»، «تفسير سورة المزمل»،
# «الحكم بين سورتي الأنفال والتوبة»، و«كلمة رحمت بالتاء المفتوحة في سبعة مواضع».
# إجابة مباشرة بعد المقدمة، جداول ملخصة، عناوين بصيغة بحث الناس، أسئلة شائعة جديدة، تصحيحات، وروابط التجويد
# والفيديو، وروابط سياقية لها من 8 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'idgham-with-and-without-ghunnah',
    'tafsir-surat-al-muzzammil-kamila',
    'between-anfal-and-tawbah',
    'taa-maftuha-marbuta-waqf',
    'teaching-kids-noon-rules-simply',
    'izhar-yasin-nun-hafs',
    'tafsir-surat-al-muddaththir-kamila',
    'tafsir-ayah-wa-min-al-layli-fatahajjad',
    'tafsir-surat-al-anfal-kamila',
    'linking-surah-endings-beginnings',
    'letters-written-not-pronounced',
    'tafsir-ayah-ahum-yaqsimuna-rahmata-rabbik',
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
    dependencies = [('blog', '0222_boost_links_20261229')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
