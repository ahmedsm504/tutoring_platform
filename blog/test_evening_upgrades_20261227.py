from django.test import TestCase


class EveningUpgrades20261227Tests(TestCase):
    """تحسين مقالات المركز 7–8 (مساء 27 ديسمبر): كل مقال فيه سؤاله الشائع الجديد وجدوله وروابطه، ومقالات قريبة بتربط له."""
    ARTICLES = {
        'istila-and-istifal-letters': (
            ('### ما هي حروف الاستفال الاثنان والعشرون؟', '## ملخص سريع: الاستعلاء والاستفال في جدول',
             '### ما معنى «خص ضغط قظ»؟', 'وَسَبْعُ عُلْوٍ خُصَّ ضَغْطٍ قِظْ حَصَرْ', '/quran/1/tajweed/', '/quran/113/tajweed/',
             '/blog/raa-two-ways-hafs/'),
            ('raa-two-ways-hafs', 'qalqalah-rules'),
        ),
        'madd-farq-and-tamkin': (
            ('### هل مد الفرق واجب أم جائز؟', '### كيف أعرف مد الفرق في المصحف؟',
             '## ملخص سريع: الفرق بين مد الفرق ومد التمكين في جدول', '/quran/10/tajweed/', '/tajweed-charts/#madd',
             '[يونس: 51]'),
            ('tajweed-applied-yunus-62-64',),
        ),
        'why-yunus-called-dhun-nun': (
            ('### هل ذو النون هو نفسه يونس عليه السلام؟', '### ما نوع الحوت الذي ابتلع يونس؟',
             '## يونس عليه السلام في سطور', '> **الجواب المختصر:**', '/blog/tafsir-surat-al-qalam-kamila/',
             '/blog/surat-as-saffat-for-kids/', '[النساء: 163]'),
            ('tafsir-surat-as-saffat-kamila', 'surat-as-saffat-for-kids'),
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

    def test_corrections(self):
        from blog.models import Post
        farq = Post.objects.get(slug='madd-farq-and-tamkin').content
        self.assertEqual(farq.count('## ملخص سريع: الفرق بين مد الفرق ومد التمكين في جدول'), 1)
        self.assertNotIn('## الفرق بين مد التمكين ومد الفرق', farq)
        self.assertIn('ثلاثة من المواضع الستة', farq)
        istila = Post.objects.get(slug='istila-and-istifal-letters').content
        self.assertNotIn('سورة الإخلاص والفلق', istila)
        self.assertNotIn('فقال ما معناه', istila)
