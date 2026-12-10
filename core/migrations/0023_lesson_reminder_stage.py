from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('core', '0022_fix_ctr_title_punctuation')]
    operations = [
        migrations.AddField(
            model_name='lesson', name='reminder_stage',
            field=models.PositiveSmallIntegerField(default=0, verbose_name='تذكير الطالب'),
        ),
    ]
