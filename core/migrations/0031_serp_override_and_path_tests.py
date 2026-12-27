from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0030_gsc_visible_path'),
    ]

    operations = [
        migrations.CreateModel(
            name='SerpOverride',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('path', models.CharField(max_length=500, unique=True, verbose_name='الرابط')),
                ('title', models.CharField(blank=True, max_length=120, verbose_name='العنوان')),
                ('description', models.CharField(blank=True, max_length=200, verbose_name='الوصف')),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'verbose_name': 'عنوان ووصف في جوجل', 'verbose_name_plural': 'عناوين وأوصاف جوجل (لأي صفحة)'},
        ),
        migrations.AlterField(
            model_name='serptitletest',
            name='post',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE,
                                    related_name='serp_tests', to='blog.post'),
        ),
        migrations.AddField(
            model_name='serptitletest',
            name='path',
            field=models.CharField(blank=True, db_index=True, max_length=500, verbose_name='الرابط'),
        ),
        migrations.AddField(
            model_name='serptitletest',
            name='source',
            field=models.CharField(choices=[('auto', 'تلقائي من كلمة البحث'), ('writer', 'مكتوب بالمراجعة')],
                                   default='auto', max_length=10, verbose_name='المصدر'),
        ),
        migrations.AlterField(
            model_name='serptitletest',
            name='new_title',
            field=models.CharField(blank=True, max_length=200, verbose_name='العنوان الجديد'),
        ),
        migrations.AddField(
            model_name='serptitletest',
            name='old_description',
            field=models.CharField(blank=True, max_length=200, verbose_name='الوصف القديم'),
        ),
        migrations.AddField(
            model_name='serptitletest',
            name='new_description',
            field=models.CharField(blank=True, max_length=200, verbose_name='الوصف الجديد'),
        ),
    ]
