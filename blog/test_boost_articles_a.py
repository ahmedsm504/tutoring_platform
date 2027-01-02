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


class BoostArticlesA20261231QarunSamawatTests(TestCase):
    ARTICLES = {
        'qarun-story-in-the-quran': (
            ('## قصة قارون مختصرة', '## جدول ملخص لقصة قارون', '## أسئلة شائعة', '[القصص: 76]', '[القصص: 81]',
             '[العنكبوت: 39-40]', '[غافر: 23-24]', '/quran/28/tajweed/', '/blog/qarun-story-for-kids/',
             'البخاري 5789 ومسلم 2088', 'البخاري 73 ومسلم 816'),
            ('qarun-story-for-kids', 'tafsir-surat-al-qasas-kamila', 'quran-topics-encyclopedia'),
        ),
        'inna-fi-khalq-as-samawat-tafsir': (
            ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '[آل عمران: 190-191]', '[البقرة: 164]',
             '[آل عمران: 195]', '/quran/3/tajweed/', '/quran/3/190/', '/blog/tafsir-surat-al-imran-kamila/',
             'البخاري 183 ومسلم 763'),
            ('tafsir-surat-al-imran-kamila', 'tafsir-ayah-waltakun-minkum-ummatun'),
        ),
    }

    def test_articles_published_complete_and_linked(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, 'quran-life')
            for text in ('/contact/',) + texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertGreaterEqual(len(post.content.split()), 2000)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_old_merged_slug_points_to_new_article(self):
        import json
        from pathlib import Path
        from django.conf import settings
        redirects = json.loads((Path(settings.BASE_DIR) / 'content_seed' / 'merged_redirects.json').read_text('utf-8'))
        self.assertEqual(redirects['tafsir-ayah-inna-fi-khalq-as-samawat'], 'inna-fi-khalq-as-samawat-tafsir')


class BoostArticlesA20261231MaddLeenTests(TestCase):
    SLUG = 'madd-al-leen'
    QUESTION = 'ما-هو-مد-اللين-وكم-أمده'

    def test_article_published_complete_and_linked(self):
        from blog.models import Post
        post = Post.objects.get(slug=self.SLUG, status='published')
        self.assertEqual(post.category.slug, 'tajweed')
        for text in ('## الجواب المختصر: ما هو مد اللين وكم حركة يمد؟', '## جدول ملخص مد اللين',
                     '## التسوية بين مد اللين والمد العارض للسكون', '## أسئلة شائعة', '[قريش: 1-4]',
                     '[مريم: 1]', '[الشورى: 1-2]', '/quran/106/tajweed/', '/blog/madd-types-tajweed/', '/contact/'):
            self.assertIn(text, post.content)
        self.assertNotIn('{{a:', post.content)
        self.assertGreaterEqual(len(post.content.split()), 2000)
        self.assertEqual(self.client.get(f'/blog/{self.SLUG}/').status_code, 200)
        for src in ('madd-types-tajweed', 'tafsir-surat-quraysh-kamila'):
            self.assertIn(f'/blog/{self.SLUG}/', Post.objects.get(slug=src).content, src)

    def test_site_question_redirects_to_article(self):
        from qna.views import question_redirects
        self.assertEqual(question_redirects()[self.QUESTION], self.SLUG)


class BoostArticlesA20270101NimatHabLanaTests(TestCase):
    ARTICLES = {
        'wa-amma-bi-nimati-rabbika-fahaddith-tafsir': (
            'quran-life',
            ('## الجواب المختصر', '## جدول ملخص: الآية في سطور', '## أسئلة شائعة', '[الضحى: 11]',
             '[الضحى: 9-11]', '[النمل: 40]', 'البخاري (4950)', 'الترمذي (2819)', 'البخاري (3464)',
             '/quran/93/tajweed/', '/quran/93/11/', '/blog/tafsir-surat-ad-duha-kamila/', '/contact/'),
            ('tafsir-surat-ad-duha-kamila', 'tafsir-ayat-index-by-surah'),
            'tafsir-ayah-wa-amma-bi-nimati-rabbik',
        ),
        'rabbana-hab-lana-min-azwajina-25-74-english': (
            'english',
            ('## Quick answer', '## Quick facts about Quran 25:74', '## Frequently asked questions',
             '(Quran 25:74)', '(Quran 25:63)', 'Muslim 1631', 'Bukhari 5090', '/quran/25/tajweed/',
             '/en/quran/25/74/', '/blog/surah-al-furqan-full-tafsir-english/', '/en/contact/'),
            ('surah-al-furqan-full-tafsir-english', 'quranic-duas-with-meaning-english',
             'quran-verses-explained-english-index'),
            'hab-lana-min-azwajina-meaning-english',
        ),
    }

    def test_articles_published_complete_and_linked(self):
        from blog.models import Post
        for slug, (cat, texts, sources, _old) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, cat)
            for text in texts:
                self.assertIn(text, post.content, (slug, text))
            self.assertNotIn('{{a:', post.content)
            self.assertGreaterEqual(len(post.content.split()), 2000)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_old_merged_slugs_point_to_new_articles(self):
        import json
        from pathlib import Path
        from django.conf import settings
        m = json.loads((Path(settings.BASE_DIR) / 'content_seed' / 'merged_redirects.json').read_text('utf-8'))
        for slug, (_c, _t, _s, old) in self.ARTICLES.items():
            self.assertEqual(m[old], slug)
            r = self.client.get(f'/blog/{old}/')
            self.assertEqual(r.status_code, 301)
            self.assertTrue(r['Location'].endswith(f'/blog/{slug}/'), r['Location'])


class BoostArticlesA20270102Dhikr159HasadTests(TestCase):
    ARTICLES = {
        'inna-nahnu-nazzalna-adh-dhikr-15-9-english': (
            'english',
            ('## Quick answer', '## Quick facts about Quran 15:9', '## Frequently asked questions',
             '(Quran 15:9)', '(Quran 41:41-42)', '(Quran 75:16-19)', 'Muslim (2865)', 'al-Bukhari 4986',
             '/quran/15/tajweed/', '/en/quran/15/9/', '/blog/surah-al-hijr-full-tafsir-english/', '/en/contact/'),
            ('surah-al-hijr-full-tafsir-english', 'quran-verses-explained-english-index'),
        ),
        'am-yahsuduna-an-nas-tafsir': (
            'quran-life',
            ('## الجواب المختصر', '## جدول ملخص: الآية في سطور', '## الفرق بين الحسد والغبطة', '## أسئلة شائعة',
             '[النساء: 54]', '[النساء: 51-52]', '[الفلق: 5]', 'البخاري 6065', 'مسلم 2963', 'الترمذي 2510',
             '/quran/4/tajweed/', '/quran/4/54/', '/blog/tafsir-surat-an-nisa-kamila/', '/contact/'),
            ('tafsir-surat-an-nisa-kamila', 'tafsir-ayat-index-by-surah'),
        ),
    }

    def test_articles_published_complete_and_linked(self):
        from blog.models import Post
        for slug, (cat, texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, cat)
            for text in texts:
                self.assertIn(text, post.content, (slug, text))
            self.assertNotIn('{{a:', post.content)
            self.assertGreaterEqual(len(post.content.split()), 2000)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_old_merged_english_slug_points_to_new_article(self):
        r = self.client.get('/blog/inna-nahnu-nazzalna-adh-dhikr-meaning-english/')
        self.assertEqual(r.status_code, 301)
        self.assertTrue(r['Location'].endswith('/blog/inna-nahnu-nazzalna-adh-dhikr-15-9-english/'), r['Location'])


class BoostArticlesA20270103ShayatinItuniBihiTests(TestCase):
    ARTICLES = {
        'wattabau-ma-tatlu-ash-shayatin-tafsir': (
            ('## الجواب المختصر', '## جدول ملخص: الآية في سطور', '## من هما هاروت وماروت؟ وما حقيقة قصتهما؟',
             '## أسئلة شائعة', '[البقرة: 102]', '[البقرة: 101]', 'صحيح مسلم (2813)', 'البخاري 2766', 'مسلم 804',
             '/quran/2/tajweed/', '/quran/2/102/', '/blog/ma-jitum-bihi-as-sihr-tafsir/', '/contact/'),
            ('tafsir-surat-al-baqarah-kamila', 'tafsir-ayat-index-by-surah'),
        ),
        'wa-qala-al-malik-ituni-bihi-tafsir': (
            ('## الجواب المختصر', '## جدول ملخص: الآيتان في سطور',
             '## كيف طلب يوسف الولاية والنبي ﷺ نهى عن طلبها؟', '## أسئلة شائعة', '[يوسف: 54-55]',
             '[القصص: 26]', 'البخاري 7146', 'مسلم 1825', 'البخاري 3382',
             '/quran/12/tajweed/', '/quran/12/54/', '/blog/tafsir-surat-yusuf-kamila/', '/contact/'),
            ('tafsir-surat-yusuf-kamila', 'tafsir-ayat-index-by-surah'),
        ),
    }

    def test_articles_published_complete_and_linked(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, 'quran-life')
            for text in texts:
                self.assertIn(text, post.content, (slug, text))
            self.assertNotIn('{{a:', post.content)
            self.assertGreaterEqual(len(post.content.split()), 2000)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
