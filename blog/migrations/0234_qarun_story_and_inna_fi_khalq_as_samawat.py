from django.db import migrations

# مقالان جديدان: «قصة قارون في القرآن مختصرة» (القصص 76-83) وتفسير «إن في خلق السماوات والأرض واختلاف الليل
# والنهار لآيات لأولي الألباب» (آل عمران 190-191). الرابط القديم tafsir-ayah-inna-fi-khalq-as-samawat بقى يحول للمقال
# الجديد بدل قسمه في وقفات آل عمران (2). + روابط ليهم من قصة قارون للأطفال وتفسير القصص كاملة وتفسير آل عمران كاملة
# ووقفات آل عمران (2) وموسوعة موضوعات القرآن. الوصف المنشور لجوجل (SearchRevision) بيفضل زي ما هو.
REFRESH = [
    'qarun-story-for-kids',
    'tafsir-surat-al-qasas-kamila',
    'tafsir-surat-al-imran-kamila',
    'tafsir-ayah-waltakun-minkum-ummatun',
    'quran-topics-encyclopedia',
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
    dependencies = [('blog', '0233_upgrade_yutimuna_hujurat_anfusikum_juz20')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
