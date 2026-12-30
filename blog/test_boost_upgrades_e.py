from django.test import TestCase


class BoostUpgradesE20261230Tests(TestCase):
    """تحسين مقالات المركز 9–10 (30 ديسمبر): سور يوم الجمعة، ربي إني لما أنزلت إلي من خير فقير، اللحن الجلي والخفي."""
    ARTICLES = {
        'friday-surahs-sunnah': (
            ('### هل تقرأ سورة الجمعة يوم الجمعة خارج الصلاة؟', '**السورة التي تقرأ يوم الجمعة هي سورة الكهف**',
             '## أي سورة تقرأ في فجر يوم الجمعة؟ السجدة والإنسان', '/quran/18/tajweed/',
             '/videos/friday-family-quran-quiz/'),
            ('surat-al-jumua-for-kids', 'tafsir-ayah-idha-nudiya-lis-salat-yawm-al-jumua'),
        ),
        'tafsir-ayah-rabbi-inni-lima-anzalta-ilayya-faqir': (
            ('### هل دعاء «رب إني لما أنزلت إلي من خير فقير» مجرب للزواج؟',
             '## «ربي إني لما أنزلت إلي من خير فقير» أم «رب إني»؟',
             '## أسئلة شائعة عن دعاء «رب إني لما أنزلت إلي من خير فقير»', '/quran/28/tajweed/',
             '/videos/wa-lasawfa-yutika-rabbuka/'),
            ('etiquette-of-dua-in-the-quran', 'surah-waqiah-for-rizq'),
        ),
        'lahn-jali-khafi-examples': (
            ('### هل ترك الغنة لحن جلي أم خفي؟', '## الفرق بين اللحن الجلي واللحن الخفي في جدول',
             '/quran/1/tajweed/', '/videos/dad-letter-pronunciation-kids/', 'واللفظ لمسلم'),
            ('makharij-al-huruf', 'beginner-memorizer-mistakes'),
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
        friday = Post.objects.get(slug='friday-surahs-sunnah').content
        self.assertEqual(friday.count('## خلاصة'), 1)
        self.assertNotIn('## تطبيق عملي', Post.objects.get(slug='tafsir-ayah-rabbi-inni-lima-anzalta-ilayya-faqir').content)
        lahn = Post.objects.get(slug='lahn-jali-khafi-examples').content
        self.assertNotIn('الجيم الفصيحة المعطشة', lahn)
        self.assertNotIn('«المستقيم» بالسين المرققة', lahn)
        self.assertEqual(lahn.count('> **الجواب المختصر:**'), 1)
