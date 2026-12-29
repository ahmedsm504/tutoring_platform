from django.test import TestCase


class BoostUpgradesC20261229Tests(TestCase):
    """تحسين مقالات المركز 9–13 (دفعة C، 29 ديسمبر): الشرح والهمزة للأطفال، والانفطار، والتكوير."""
    ARTICLES = {
        'surat-ash-sharh-for-kids': (
            ('## أسئلة شائعة عن شرح سورة الشرح وسورة الهمزة للأطفال', '### كيف أشرح سورة الهمزة للأطفال؟',
             '## جدول ملخص: 10 سور من الشرح إلى الهمزة للأطفال', '> **الجواب المختصر (تفسير سورة الشرح للأطفال):**',
             '/quran/94/tajweed/', '/quran/104/tajweed/', '/videos/adab-al-hiwar-quran-class/', '[الهمزة: 9]'),
            ('tafsir-surat-ash-sharh-kamila', 'tafsir-surat-al-humazah-kamila'),
        ),
        'tafsir-surat-al-infitar-kamila': (
            ('## أسئلة شائعة عن سورة الانفطار', '### ما معنى كلمة «ما غرك» في سورة الانفطار؟',
             '### ما معنى الانفطار في القرآن الكريم؟', '## معاني كلمات سورة الانفطار', '> **الجواب المختصر:**',
             '/quran/82/tajweed/', '/blog/tafsir-surat-at-takwir-kamila/', '[المزمل: 18]'),
            ('tafsir-surat-al-inshiqaq-kamila',),
        ),
        'tafsir-surat-at-takwir-kamila': (
            ('## أسئلة شائعة عن سورة التكوير', '### ما فضل سورة التكوير؟', '## فضل سورة التكوير',
             '## نص سورة التكوير مكتوبة كاملة بالتشكيل', '## تفسير سورة التكوير في جدول', '> **الجواب المختصر:**',
             '/quran/81/tajweed/', '/blog/tafsir-surat-al-infitar-kamila/'),
            ('tafsir-surat-al-inshiqaq-kamila',),
        ),
    }

    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            for text in texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertLessEqual(len(post.meta_description), 160)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        takwir = Post.objects.get(slug='tafsir-surat-at-takwir-kamila').content
        self.assertNotIn('## أسئلة إضافية عن سورة التكوير', takwir)
        self.assertNotIn('## لطائف وفوائد إضافية من سورة التكوير', takwir)
        self.assertNotIn('نعم الخلق الثلاث', Post.objects.get(slug='tafsir-surat-al-infitar-kamila').content)
        self.assertNotIn('محتويات الصفحة باختصار', Post.objects.get(slug='surat-ash-sharh-for-kids').content)
