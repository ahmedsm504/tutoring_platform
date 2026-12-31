from django.test import TestCase


class BoostUpgrades20261231ThuTests(TestCase):
    """تحسين 3 مقالات (31 ديسمبر): «يؤتي الحكمة من يشاء»، «وقضى ربك... وبالوالدين إحسانا»، ومتشابهات الجزء 24."""
    ARTICLES = {
        'tafsir-ayah-yuti-al-hikmata-man-yasha': (
            '**الجواب المختصر:**',
            ('### في أي سورة «يؤتي الحكمة من يشاء»؟', '### هل الحكمة في الآية هي النبوة؟', '## الآية في سطور',
             '/quran/2/tajweed/', '/quran/2/tafsir/'),
            ('tafsir-ayah-ataina-luqmana-al-hikma',),
        ),
        'tafsir-ayah-wakhfid-lahuma-janah-adh-dhull': (
            '**الجواب المختصر:**',
            ('### في أي سورة «وقضى ربك ألا تعبدوا إلا إياه وبالوالدين إحسانا»؟', '### ما معنى «وقضى ربك» في الآية؟',
             '## الآيتان في سطور', '/quran/17/tajweed/', '/quran/17/tafsir/', '[الإسراء: 25]'),
            ('surat-al-isra-for-kids', 'tafsir-surat-al-isra-kamila'),
        ),
        'juz-24-memorization-plan': (
            '**الجواب المختصر:**',
            ('## متشابهات الجزء الرابع والعشرين: 10 مواضع يخطئ فيها الحفاظ', '### ما متشابهات الجزء الرابع والعشرين؟',
             '### ما متشابهات الزمر وغافر وفصلت مع بعضها؟', '/videos/quran-tasmee-recite-from-memory/',
             '/questions/question/كيف-أرتب-الحواميم-السبع-في-ذهني/'),
            ('tafsir-surat-ghafir-kamila', 'mutashabihat-lafziyya-dabt'),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (answer, texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertEqual(post.content.count(answer), 1, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertNotIn('](/questions/)', post.content)
            self.assertLessEqual(len(post.meta_description), 160)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        self.assertNotIn('خمس مرات', Post.objects.get(slug='tafsir-surat-ghafir-kamila').content)
        self.assertNotIn('## دروس عملية من الآية', Post.objects.get(slug='tafsir-ayah-yuti-al-hikmata-man-yasha').content)
