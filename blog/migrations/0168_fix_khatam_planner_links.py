"""روابط داخلية غلط في بعض المقالات العربي: /quran/khatam-planner/ (مش موجودة) -> /quran/khatma/ (حاسبة الختمة).
الروابط الإنجليزي /en/quran/khatam-planner/ سليمة ومش بتتلمس."""
from django.db import migrations

OLD, NEW = 'href="/quran/khatam-planner/', 'href="/quran/khatma/'


def fix(apps, schema_editor):
    Post = apps.get_model('blog', 'Post')
    for p in Post.objects.filter(content__contains=OLD).only('id', 'content'):
        p.content = p.content.replace(OLD, NEW)
        p.save(update_fields=['content'])


class Migration(migrations.Migration):
    dependencies = [('blog', '0167_faqir_and_miskin_article')]
    operations = [migrations.RunPython(fix, migrations.RunPython.noop)]
