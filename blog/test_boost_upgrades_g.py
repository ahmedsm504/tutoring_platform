from django.test import TestCase


class BoostUpgradesG20270101Tests(TestCase):
    """تحسين «وأوحينا إلى أم موسى»، «ورضوان من الله أكبر»، وJuz 19 in English: سؤال شائع جديد وإجابة مختصرة وروابط."""
    ARTICLES = {
        'tafsir-ayah-wa-awhayna-ila-ummi-musa': (
            ('### هل الآية «أن اقذفيه في اليم» أم «فألقيه في اليم»؟', '> **الجواب المختصر:**',
             '### نهى الله أم موسى في قوله «ولا تخافي» عن الخوف عليه من ماذا؟',
             '## «فألقيه في اليم» و«اقذفيه في التابوت»: الجمع بين آيتي القصص وطه', '/quran/28/tajweed/',
             '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-al-qasas-kamila/', '/blog/tafsir-surat-taha-kamila/'),
            ('musa-in-the-quran',),
        ),
        'tafsir-ayah-wa-ridwanun-mina-allahi-akbar': (
            ('### في أي سورة وردت «ورضوان من الله أكبر ذلك هو الفوز العظيم»؟', '> **الجواب المختصر:**',
             '## كيف تنال رضوان الله؟ أسباب من القرآن والسنة الصحيحة', '/quran/9/tajweed/',
             '/blog/tafsir-surat-at-tawbah-kamila/'),
            ('tafsir-surat-at-tawbah-kamila',),
        ),
        'juz-19-of-the-quran-summary-english': (
            ('### Where does Juz 19 start and end?', '### What is Para 19 called?', '> **Quick answer:**',
             '/en/quran/juz/19/', '/blog/rabbana-hab-lana-min-azwajina-25-74-english/',
             '/blog/sajdah-verses-quran-list-english/', '(Hizb 38 starts here, at verse 111.)'),
            ('surah-al-furqan-full-tafsir-english', 'surah-ash-shuara-full-tafsir-english'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertNotIn('/blog/tafsir-surat-ash-shuara/#تفسير-سورة-القصص', post.content)
            self.assertNotIn('/blog/tafsir-surat-al-anfal/#تفسير-سورة-التوبة', post.content)
            self.assertNotIn('أسألك رضاك والجنة', post.content)
            self.assertNotIn('with Hizb 38 starting at verse 111', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
