from django.db import migrations
from django.utils.dateparse import parse_datetime

# 10 فيديوهات قصيرة اترفعت على قناة منصة العجمي التعليمية يوم 19 ديسمبر 2026 (صاحب الموقع بعت روابطها).
# عنوانها على يوتيوب واحد، فالعنوان هنا بنفس الكلام ومعاه رقم الفيديو عشان كل صفحة ليها عنوان مختلف.
# الوقت = وقت إرسال الرابط (القاهرة) بالتوقيت العالمي.
SHORTS = [
    ('oHt-6FbMxng', '11:27'), ('cJcEf4FaZXE', '11:30'), ('ih2npFvmznU', '11:32'), ('rnFUwzE0pfw', '11:40'),
    ('ynNcFhkVSpQ', '11:47'), ('FWmrtbhjcwk', '11:52'), ('xchV1Ljwo1g', '11:55'), ('Y1ye_YTAZ98', '12:00'),
    ('tkdyr3oxf0s', '12:05'), ('x8zWWce9uzg', '12:11'),
]
CAPTION = 'لأن رحلة تعلُّم القرآن تستحق بداية مميزة، جعلناها أسهل مع منصة العجمي التعليمية'
DESCRIPTION = (f'فيديو قصير من قناة منصة العجمي التعليمية على يوتيوب: «{CAPTION}».\n'
               'منصة العجمي بتقدم حصص فردية أونلاين لتحفيظ القرآن الكريم والتجويد للأطفال والكبار، '
               'من أي دولة وبتوقيت بلدك، وأول حلقة تجريبية مجانية.')


def add(apps, schema_editor):
    Video = apps.get_model('videos', 'Video')
    Post = apps.get_model('blog', 'Post')
    guide = Post.objects.filter(slug='free-trial-quran-class-guide', status='published').first()
    for n, (yid, hm) in enumerate(SHORTS, 1):
        if Video.objects.filter(youtube_id=yid).exists():
            continue  # لو اتضاف من الأدمن قبل كده مانلمسوش
        Video.objects.create(
            youtube_url=f'https://www.youtube.com/shorts/{yid}', youtube_id=yid,
            slug=f'quran-learning-journey-short-{n}',
            title=f'لأن رحلة تعلُّم القرآن تستحق بداية مميزة ({n} من 10)',
            description=DESCRIPTION, category='other', is_short=True, related_post=guide,
            published_at=parse_datetime(f'2026-12-19T{hm}:00+00:00'),
        )


class Migration(migrations.Migration):
    dependencies = [('videos', '0003_link_videos_to_articles'), ('blog', '0185_ayat_plural_fix')]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
