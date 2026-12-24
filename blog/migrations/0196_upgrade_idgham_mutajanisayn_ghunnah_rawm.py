from django.db import migrations

# تحسين 3 مقالات تجويد واقفة في المركز 7–8: إدغام المتجانسين، ومراتب الغنة الخمس، والروم والإشمام
# (إجابة مباشرة، جدول ملخص، أسئلة شائعة جديدة، تصحيحات، روابط) + روابط لها من 6 مقالات قريبة.
# العنوان والرابط وتاريخ النشر زي ما هم. والوصف اللي اتنشر لجوجل (SearchRevision) بيفضل زي ما هو
# عشان قياس تجربة الـ snippet الشغالة مايتلخبطش.
REFRESH = [
    'idgham-mutajanisayn',
    'ghunnah-five-levels',
    'rawm-ishmam-waqf-guide',
    'idgham-with-and-without-ghunnah',
    'shidda-rakhawa-letters',
    'noon-sakinah-tanween-rules',
    'meem-sakinah-rules',
    'quran-waqf-signs-meaning',
    'taa-maftuha-marbuta-waqf',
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
    dependencies = [('blog', '0195_easy_for_remembrance_and_ankabut_parable')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
