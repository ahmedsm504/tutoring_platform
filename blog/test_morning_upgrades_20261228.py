from django.test import TestCase


class MorningUpgrades20261228Tests(TestCase):
    """تحسين مقالات المركز 10–13 (تشغيل الصبح): كل مقال فيه سؤاله الشائع الجديد وإجابته المختصرة وروابطه، ومقالات قريبة بتربط له."""
    ARTICLES = {
        'tafsir-surat-an-nasr-kamila': (
            ('## أسئلة شائعة عن تفسير سورة النصر', '### هل سورة النصر مكية أم مدنية؟', '> **الجواب المختصر:**',
             '## تفسير «إذا جاء نصر الله والفتح» (الآية 1)', '/quran/110/tajweed/',
             '/videos/juz-amma-challenge-30-days-kids/'),
            ('tafsir-surat-al-kafirun-kamila', 'tafsir-surat-al-masad-kamila'),
        ),
        'tafsir-ayah-fabiayyi-ala-i-rabbikuma': (
            ('## أسئلة شائعة عن «فبأي آلاء ربكما تكذبان»', '## ماذا يقال عند سماع «فبأي آلاء ربكما تكذبان»؟',
             '> **الجواب المختصر:**', '## كم مرة تكررت «فبأي آلاء ربكما تكذبان» ومواضعها؟', '/quran/55/tajweed/',
             '/blog/tafsir-surat-ar-rahman-kamila/'),
            ('surat-ar-rahman-for-kids', 'shukr-gratitude-in-the-quran'),
        ),
        'surah-al-adiyat-full-tafsir-english': (
            ('### Is Surah Al-Adiyat Meccan or Medinan?', '> **Short answer:**', '## What Does Al-\'Adiyat Mean?',
             '## Surah Al-Adiyat in English: Verse-by-Verse Translation', '/quran/100/tajweed/',
             '/blog/surah-az-zalzalah-full-tafsir-english/'),
            ('surah-az-zalzalah-full-tafsir-english', 'surah-al-qariah-full-tafsir-english'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_repetitive_lists_removed(self):
        from blog.models import Post
        nasr = Post.objects.get(slug='tafsir-surat-an-nasr-kamila').content
        self.assertNotIn('## لطائف وفوائد إضافية من سورة النصر', nasr)
        self.assertNotIn('## أسئلة إضافية عن سورة النصر', nasr)
        rahman = Post.objects.get(slug='tafsir-ayah-fabiayyi-ala-i-rabbikuma').content
        self.assertNotIn('## ثمرات التدبر في هذه الآية', rahman)
        self.assertNotIn('/blog/tafsir-surat-at-tur/#', rahman)
