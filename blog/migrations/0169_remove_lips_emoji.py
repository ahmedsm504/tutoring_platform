from django.db import migrations


def fix(apps, schema_editor):
    # إيموجي الشفايف مش مناسب في محتوى قرآني: بنشيله من المقالات (كان في عنوان فرعي بس)
    Post = apps.get_model('blog', 'Post')
    for p in Post.objects.filter(content__contains='👄'):
        p.content = p.content.replace(' 👄', '').replace('👄', '')
        p.save(update_fields=['content'])


class Migration(migrations.Migration):
    dependencies = [('blog', '0168_fix_khatam_planner_links')]
    operations = [migrations.RunPython(fix, migrations.RunPython.noop)]
