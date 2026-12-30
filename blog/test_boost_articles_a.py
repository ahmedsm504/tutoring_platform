from django.test import TestCase


class BoostArticlesA20261228Tests(TestCase):
    ARTICLES = {
        'wa-in-yakad-layuzliqunaka-bi-absarihim-tafsir': (
            ('[القلم: 51]', '/quran/68/tajweed/', '/quran/68/51/', '/blog/ruqyah-shariyyah-self/', 'البخاري (5740)'),
            ('tafsir-surat-al-qalam-kamila', 'ruqyah-shariyyah-self'),
        ),
        'in-allaha-la-yazlimu-mithqala-dharra-tafsir': (
            ('[النساء: 40]', '/quran/4/tajweed/', '/quran/4/40/', '/blog/tafsir-surat-an-nisa-kamila/', 'البخاري (7439)'),
            ('tafsir-surat-an-nisa-kamila', 'tafsir-ayah-wa-nadau-al-mawazin-al-qist'),
        ),
    }

    def test_articles_published_complete_and_linked(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, 'quran-life')
            for text in ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '/contact/') + texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertGreaterEqual(len(post.content.split()), 2000)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class BoostArticlesA20261229Tests(TestCase):
    ARTICLES = {
        'qul-ya-ibadiya-alladhina-asrafu-tafsir': (
            ('[الزمر: 53]', '[النساء: 48]', '/quran/39/tajweed/', '/quran/39/53/', 'البخاري في صحيحه (4810)'),
            ('tafsir-surat-az-zumar-kamila', 'tafsir-ayah-tubu-ila-allah-tawbatan-nasuha'),
        ),
        'qul-allahumma-fatir-as-samawat-tafsir': (
            ('[الزمر: 46]', '[الزمر: 45]', '/quran/39/tajweed/', '/quran/39/46/', 'مسلم في صحيحه (770)'),
            ('tafsir-surat-az-zumar-kamila',),
        ),
    }

    def test_articles_published_complete_and_linked(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, 'quran-life')
            for text in ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '/contact/') + texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertGreaterEqual(len(post.content.split()), 2000)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class BoostArticlesA20261229NightTests(TestCase):
    ARTICLES = {
        'qul-liman-al-ard-wa-man-fiha-tafsir': (
            'quran-life',
            ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '[المؤمنون: 84-89]', '/quran/23/tajweed/',
             '/quran/23/84/', 'مسلم في صحيحه (1185)', 'فأنى تسحرون'),
            ('tafsir-surat-al-muminun-kamila',),
        ),
        'my-lord-neither-errs-nor-forgets-quran-20-52': (
            'english',
            ('## The short answer', '## Quick summary', '## Frequently asked questions', '(Quran 20:52)',
             '/quran/20/tajweed/', '/en/quran/20/52/', 'Sahih Muslim 2653', 'neither errs nor forgets'),
            ('surah-taha-full-tafsir-english',),
        ),
    }

    def test_articles_published_complete_and_linked(self):
        from blog.models import Post
        for slug, (cat, texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, cat)
            for text in ('/contact/',) + texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertGreaterEqual(len(post.content.split()), 2000)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class BoostArticlesA20261230Tests(TestCase):
    ARTICLES = {
        'kalla-inna-maiya-rabbi-sayahdin-tafsir': (
            'quran-life',
            ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '[الشعراء: 62]', '[الشعراء: 15]',
             '/quran/26/tajweed/', '/quran/26/62/', 'البخاري (2004) ومسلم (1130)', 'إنا لمدركون'),
            ('tafsir-surat-ash-shuara-kamila', 'tafsir-ayah-inni-dhahibun-ila-rabbi-sayahdin'),
        ),
        'friday-fajr-prayer-surahs-english': (
            'english',
            ('## The short answer', '## Quick summary', '## Frequently asked questions', '(Quran 32:15)',
             '(Quran 76:1)', '/quran/32/tajweed/', '/quran/76/tajweed/', 'al-Bukhari (891) and Muslim (880)'),
            ('surah-as-sajdah-full-tafsir-english', 'surah-as-sajdah-for-kids-english'),
        ),
    }

    def test_articles_published_complete_and_linked(self):
        from blog.models import Post
        for slug, (cat, texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, cat)
            for text in ('/contact/',) + texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertGreaterEqual(len(post.content.split()), 2000)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class BoostArticlesA20261230YaAyyuhaTests(TestCase):
    SLUG = 'ya-ayyuha-madd-muttasil-or-munfasil'

    def test_article_published_complete_and_linked(self):
        from blog.models import Post
        post = Post.objects.get(slug=self.SLUG, status='published')
        self.assertEqual(post.category.slug, 'tajweed')
        for text in ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '/contact/', '[البقرة: 21]',
                     '[آل عمران: 66]', '[البقرة: 35]', '/quran/2/tajweed/', '/quran/3/tajweed/',
                     '/blog/madd-al-badal/', '/blog/hafs-tayyiba-qasr-munfasil/', 'منفصلًا حكميًّا'):
            self.assertIn(text, post.content)
        self.assertNotIn('{{a:', post.content)
        self.assertGreaterEqual(len(post.content.split()), 2000)
        self.assertEqual(self.client.get(f'/blog/{self.SLUG}/').status_code, 200)
        for src in ('hafs-tayyiba-qasr-munfasil', 'alifs-dropped-in-wasl', 'tafsir-ayah-ya-ayyuha-al-muddaththir'):
            self.assertIn(f'/blog/{self.SLUG}/', Post.objects.get(slug=src).content, src)

    def test_site_question_redirects_to_article(self):
        from qna.views import question_redirects
        self.assertEqual(question_redirects()['هل-المد-في-يا-أيها-منفصل-أم-متصل'], self.SLUG)
