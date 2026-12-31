from django.db import migrations

# مقالان جديدان: تفسير «قل بفضل الله وبرحمته فبذلك فليفرحوا هو خير مما يجمعون» (يونس 58) وتفسير «فمن كان يرجو
# لقاء ربه فليعمل عملا صالحا ولا يشرك بعبادة ربه أحدا» (الكهف 110، شرطا قبول العمل). الرابط القديم
# tafsir-ayah-faman-kana-yarju-liqaa-rabbih بقى يحول للمقال الجديد بدل قسمه في تفسير سورة الكهف (المدمج).
# + روابط ليهم من تفسير سورة يونس وسورة الكهف (الكاملة والمدمجة). الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'tafsir-surat-yunus-kamila',
    'tafsir-surat-yunus',
    'tafsir-surat-al-kahf-kamila',
    'tafsir-surat-al-kahf',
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
    dependencies = [('blog', '0237_upgrade_hikma_walidayn_juz24')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
