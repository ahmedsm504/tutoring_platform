from django.db import migrations

# 1) مقالين تفسير إنجليزي بيظهروا في جوجل لسؤال «in which surah is the verse ...» ومحدش بيدوس:
#    إجابة مباشرة في أول المقال + وصف جوجل بالإجابة (من ملفاتهم في content_seed).
# 2) ملخصات الأجزاء الإنجليزي: الناس في باكستان والهند بتدوّر بـ «para 6» مش «juz 6» → عنوان جوجل فيه الاتنين.
#    بس للمقالات اللي معندهاش عنوان جوجل (عشان مانبوظش تجربة شغالة من محسّن نسبة النقر).
REFRESH = ['surah-al-qamar-full-tafsir-english', 'surah-ash-shura-full-tafsir-english']


def run(apps, schema_editor):
    from content_seed.seeding import refresh_articles
    refresh_articles(apps, REFRESH)
    Post = apps.get_model('blog', 'Post')
    for n in range(1, 31):
        title = f'Juz {n} (Para {n}) of the Quran: Summary, Themes and Key Verses'
        Post.objects.filter(slug=f'juz-{n}-of-the-quran-summary-english', serp_title='').update(serp_title=title)


def undo(apps, schema_editor):
    Post = apps.get_model('blog', 'Post')
    for n in range(1, 31):
        Post.objects.filter(slug=f'juz-{n}-of-the-quran-summary-english',
                            serp_title=f'Juz {n} (Para {n}) of the Quran: Summary, Themes and Key Verses').update(serp_title='')


class Migration(migrations.Migration):
    dependencies = [('blog', '0170_improve_voice_quran_article')]
    operations = [migrations.RunPython(run, undo)]
