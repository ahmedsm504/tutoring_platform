from django.test import TestCase


class BoostUpgradesC20261227Tests(TestCase):
    """تحسين مقالات المركز 6–20 (دفعة C): كل مقال فيه سؤاله الشائع الجديد وروابطه، ومقالات قريبة بتربط له."""
    ARTICLES = {
        'madd-types-tajweed': (
            ('### كم عدد أنواع المدود في التجويد؟', '## أنواع المدود في القرآن: كيف تحدد نوع المد في أي كلمة؟',
             '/quran/1/tajweed/', '/blog/rawm-ishmam-waqf-guide/'),
            ('fasila-verse-endings-in-the-quran',),
        ),
        'hamzat-wasl-ibtida': (
            ('### متى نبدأ بهمزة الوصل مكسورة؟', '> **الجواب المختصر:**', '/quran/96/tajweed/',
             '/blog/hamza-wasl-qat-quran-quiz/'),
            ('alifs-dropped-in-wasl',),
        ),
        'why-is-it-called-juz-amma': (
            ('### هل لكل أجزاء القرآن أسماء مثل جزء عم؟', '## جزء عم من أي سورة إلى أي سورة؟',
             '/videos/juz-amma-challenge-30-days-kids/', '/quran/78/tajweed/', '/quran/juz/30/', 'واللفظ لمسلم'),
            ('juz-30-themes-and-summary', 'juz-amma-plan-for-adults'),
        ),
        '30-juz-of-the-quran-guide-english': (
            ('### Is a para the same as a juz?', '## What is a juz in the Quran?', '> **Quick answer:**',
             '/en/quran/juz/', '/blog/finish-quran-in-ramadan-english/'),
            ('madinah-vs-indopak-mushaf-english', 'finish-quran-in-ramadan-english'),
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

    def test_juz_amma_and_madd_corrections(self):
        from blog.models import Post
        madd = Post.objects.get(slug='madd-types-tajweed').content
        self.assertNotIn('نُوحِيهَآ', madd)
        self.assertEqual(madd.count('## أنواع المدود مع الأمثلة في جدول واحد'), 1)
        self.assertNotIn('## جدول مختصر لعدد الحركات', madd)
        amma = Post.objects.get(slug='why-is-it-called-juz-amma').content
        self.assertIn('النازعات (46 آية)', amma)
        self.assertIn('البينة والزلزلة والنصر', amma)
