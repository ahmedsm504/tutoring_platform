from django.test import TestCase


class BoostUpgradesH20270101Tests(TestCase):
    """تحسين «تتجافى جنوبهم»، «جعلكم خلائف الأرض»، وSurah Al-Qalam in English: سؤال شائع جديد وإجابة مختصرة وروابط."""
    ARTICLES = {
        'tafsir-ayah-tatajafa-junubuhum': (
            ('### في أي سورة «تتجافى جنوبهم عن المضاجع»؟', '> **الجواب المختصر:**',
             '### الوقفة الثانية: تفسير «يدعون ربهم خوفا وطمعا»', '/quran/32/tajweed/',
             '/videos/prayer-is-your-connection-with-allah/', '/blog/tafsir-surat-as-sajdah-kamila/',
             '/blog/revising-hifz-in-night-prayer/'),
            ('juz-21-themes-and-summary', 'revising-hifz-in-night-prayer'),
        ),
        'tafsir-ayah-jaalakum-khalaifa-al-ard': (
            ('### هل في القرآن آية «فضل الله بعضكم على بعض درجات»؟', '> **الجواب المختصر:**',
             '## «فضل الله بعضكم على بعض» و«جعلنا بعضكم فوق بعض درجات»: أين وردت في القرآن؟',
             '/quran/6/tajweed/', '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-al-anam-kamila/',
             '/blog/tafsir-ayah-ahum-yaqsimuna-rahmata-rabbik/', '[فاطر: 39]', '[النساء: 32]'),
            ('tafsir-surat-al-anam-kamila', 'juz-8-themes-and-summary'),
        ),
        'surah-al-qalam-full-tafsir-english': (
            ('### Does Surah Al-Qalam talk about a fault-finder?', '> **Quick answer:**',
             '## Does Surah Al-Qalam Talk About a Fault-Finder Looking for Sin in Others?', '(Quran 68:10-11)',
             '(Quran 49:12)', '/quran/68/tajweed/', '/videos/adab-al-hiwar-quran-class/',
             '/blog/surah-al-humazah-full-tafsir-english/', '/blog/tafsir-surat-al-qalam-kamila/'),
            ('surah-al-humazah-full-tafsir-english', 'juz-29-of-the-quran-summary-english'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertNotIn('/blog/tafsir-surat-luqman/#تفسير-سورة-السجدة', post.content)
            self.assertNotIn('### كيف أداوم على قيام الليل؟', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_linked_pages_exist(self):
        for url in ('/quran/32/tajweed/', '/quran/6/tajweed/', '/quran/68/tajweed/',
                    '/videos/prayer-is-your-connection-with-allah/', '/videos/wa-lasawfa-yutika-rabbuka/',
                    '/videos/adab-al-hiwar-quran-class/', '/blog/tafsir-surat-as-sajdah-kamila/',
                    '/blog/revising-hifz-in-night-prayer/', '/blog/tafsir-ayah-wa-min-al-layli-fatahajjad/',
                    '/blog/tafsir-ayah-ahum-yaqsimuna-rahmata-rabbik/', '/blog/tafsir-surat-al-qalam-kamila/'):
            self.assertEqual(self.client.get(url).status_code, 200, url)
