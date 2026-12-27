from django.db import migrations

# تحسين 4 مقالات في المركز 6–13: «ولا تتمنوا ما فضل الله به بعضكم على بعض»، «ونزلنا عليك الكتاب تبيانا لكل شيء»،
# «ولا تجعل يدك مغلولة إلى عنقك ولا تبسطها كل البسط»، و«إنما أمره إذا أراد شيئا أن يقول له كن فيكون».
# إجابة مباشرة وجدول ملخص في أول كل مقال، عناوين بصيغة أسئلة الباحثين (سبب نزول النساء 32، تفسير يس 83،
# معنى «ملوما محسورا»)، أسئلة شائعة جديدة، حذف القوائم المكررة، وتصحيح روابط تفسير السور (النساء والنحل والإسراء
# ويس كاملة) + روابط تجويد السور وفيديو، وروابط لها من 4 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم، والوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-ayah-wala-tatamannaw-ma-faddala-allah',
    'tafsir-ayah-tibyanan-likulli-shay',
    'tafsir-ayah-yadaka-maghlulatan',
    'tafsir-ayah-innama-amruhu-idha-arada-shayan',
    'tafsir-surat-an-nisa-kamila',
    'tafsir-surat-an-nahl-kamila',
    'tafsir-surat-al-isra-kamila',
    'tajweed-applied-yasin-ending',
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
    dependencies = [('blog', '0206_upgrade_istila_madd_farq_yunus')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
