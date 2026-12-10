"""تجارب العناوين الشغالة: نشيل علامة الترقيم اللي لزقت في كلمة البحث (زي «في شهر؟ | مؤسسة العجمي»)."""
import re

from django.db import migrations

STRAY = re.compile(r'\s*[؟،؛]+(?=\s*(?:\||:|$))')


def fix(apps, schema_editor):
    SerpTitleTest = apps.get_model('core', 'SerpTitleTest')
    for t in SerpTitleTest.objects.filter(status='active'):
        clean = STRAY.sub('', t.new_title).strip()
        if clean == t.new_title:
            continue
        post = t.post
        if post.serp_title == t.new_title:
            post.serp_title = clean
            post.save(update_fields=['serp_title'])
        t.new_title = clean
        t.save(update_fields=['new_title'])


class Migration(migrations.Migration):
    dependencies = [('core', '0021_gsc_status_snapshots'), ('blog', '0170_improve_voice_quran_article')]
    operations = [migrations.RunPython(fix, migrations.RunPython.noop)]
