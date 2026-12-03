from django.db import migrations

# كل فيديو يلينك على المقال اللي بيشرح نفس الموضوع («اقرأ أكتر» تحت الفيديو). مش بيغيّر فيديو اتربط يدوي قبل كده.
LINKS = {
    'adab-al-hiwar-quran-class': 'friendship-lessons-for-kids',
    'alagme-educational-games-for-kids': 'teaching-quran-to-kids',
    'dad-letter-pronunciation-kids': 'alif-tafkhim-and-tarqiq',
    'tajweed-class-noon-sakinah-recording': 'noon-sakinah-tanween-rules',
    'prayer-is-your-connection-with-allah': 'sunnah-surahs-in-prayers',
    'wa-lasawfa-yutika-rabbuka': 'tafsir-surat-ad-duha-kamila',
    'first-quran-class-free-trial': 'free-trial-quran-class-guide',
    'return-to-allah-reminder': 'tafsir-ayah-tubu-ila-allah-tawbatan-nasuha',
}


def run(apps, schema_editor):
    Video = apps.get_model('videos', 'Video')
    Post = apps.get_model('blog', 'Post')
    for vslug, pslug in LINKS.items():
        post = Post.objects.filter(slug=pslug, status='published').first()
        if post:
            Video.objects.filter(slug=vslug, related_post__isnull=True).update(related_post=post)


class Migration(migrations.Migration):
    dependencies = [('videos', '0002_seed_channel_videos'), ('blog', '0165_shorten_english_juz_metas')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
