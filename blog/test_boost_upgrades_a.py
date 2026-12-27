from django.test import TestCase


class BoostUpgradesA20261228Tests(TestCase):
    """تحسين مقالات المركز 6–13 (دفعة A): كل مقال فيه سؤاله الشائع الجديد وإجابته المختصرة وروابطه، ومقالات قريبة بتربط له."""
    ARTICLES = {
        'tafsir-ayah-wala-tatamannaw-ma-faddala-allah': (
            ('### ما سبب نزول آية «ولا تتمنوا ما فضل الله به بعضكم على بعض»؟', '> **الجواب المختصر:**',
             '## تفسير «للرجال نصيب مما اكتسبوا وللنساء نصيب مما اكتسبن» وسبب نزولها',
             '/quran/4/tajweed/', '/videos/wa-lasawfa-yutika-rabbuka/', '/blog/tafsir-surat-an-nisa-kamila/'),
            ('tafsir-surat-an-nisa-kamila',),
        ),
        'tafsir-ayah-tibyanan-likulli-shay': (
            ('### هل يعني «تبيانا لكل شيء» أن القرآن فيه تفاصيل كل العلوم؟', '> **الجواب المختصر:**',
             '## تفسير «ونزلنا عليك الكتاب تبيانا لكل شيء»', '/quran/16/tajweed/',
             '/blog/tafsir-surat-an-nahl-kamila/'),
            ('tafsir-surat-an-nahl-kamila',),
        ),
        'tafsir-ayah-yadaka-maghlulatan': (
            ('### «اليد المغلولة» تدل على البخل، فعلام يدل «بسط اليد كل البسط»؟', '> **الجواب المختصر:**',
             '## تفسير «ولا تبسطها كل البسط فتقعد ملوما محسورا»', '/quran/17/tajweed/',
             '/blog/tafsir-surat-al-isra-kamila/', '/blog/tafsir-ayah-wa-ma-anfaqtum-fahuwa-yukhlifuh/'),
            ('tafsir-surat-al-isra-kamila',),
        ),
        'tafsir-ayah-innama-amruhu-idha-arada-shayan': (
            ('### ما معنى «ملكوت» في قوله «بيده ملكوت كل شيء»؟', '> **الجواب المختصر:**',
             '## تفسير «فسبحان الذي بيده ملكوت كل شيء وإليه ترجعون»', '/quran/36/tajweed/',
             '/blog/tafsir-surat-ya-sin-kamila/', '/blog/tajweed-applied-yasin-ending/'),
            ('tajweed-applied-yasin-ending',),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertNotIn('/blog/tafsir-surat-saba/#', post.content)
            self.assertNotIn('/blog/tafsir-surat-an-nahl/#تفسير-سورة-الإسراء', post.content)
            self.assertNotIn('## دروس عملية من الآية\n', post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
