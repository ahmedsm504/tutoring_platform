import json
from pathlib import Path

from django.conf import settings
from django.test import TestCase


class BoostArticlesB20261227Tests(TestCase):
    ARTICLES = {
        'wa-idha-saalaka-ibadi-tafsir': (
            ('[البقرة: 186]', '/quran/2/tajweed/', '/quran/2/186/', '/blog/ya-zawaid-hafs-atani/'),
            ('tafsir-surat-al-baqarah-kamila', 'tafsir-ayah-ashaddu-hubban-lillah'),
        ),
        'zahara-al-fasad-fil-barr-wal-bahr-tafsir': (
            ('[الروم: 41]', '/quran/30/tajweed/', '/quran/30/41/', '/blog/tafsir-surat-ar-rum-kamila/'),
            ('tafsir-surat-ar-rum-kamila', 'tafsir-surat-al-ankabut'),
        ),
    }

    def test_articles_published_complete_and_linked(self):
        from blog.models import Post
        for slug, (texts, sources) in self.ARTICLES.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, 'quran-life')
            for text in ('## الجواب المختصر', '## أسئلة شائعة', '/contact/') + texts:
                self.assertIn(text, post.content, slug)
            self.assertNotIn('{{a:', post.content)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_question_and_old_merged_slugs_point_to_articles(self):
        base = Path(settings.BASE_DIR) / 'content_seed'
        q = json.loads((base / 'question_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(q['ما-معنى-ظهر-الفساد-في-البر-والبحر-بما-كسبت-أيدي-الناس'],
                         'zahara-al-fasad-fil-barr-wal-bahr-tafsir')
        m = json.loads((base / 'merged_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(m['tafsir-ayah-wa-idha-saalaka-ibadi'], 'wa-idha-saalaka-ibadi-tafsir')
        self.assertEqual(m['tafsir-ayah-zahara-al-fasadu'], 'zahara-al-fasad-fil-barr-wal-bahr-tafsir')


class BoostArticlesB20261228Tests(TestCase):
    ARTICLES = {
        'hatta-idha-daqat-alayhimu-al-ard-tafsir': (
            ('[التوبة: 118]', '[التوبة: 117]', 'البخاري (4418)', '/quran/9/tajweed/', '/quran/9/118/',
             '/blog/tafsir-surat-at-tawbah-kamila/'),
            ('tafsir-surat-at-tawbah-kamila', 'tafsir-surat-al-anfal'),
        ),
        'fasayakfikahumu-allah-tafsir': (
            ('[البقرة: 137]', '[البقرة: 136]', '## إعراب', '/quran/2/tajweed/', '/quran/2/137/',
             '/blog/tafsir-ayah-alaysa-allahu-bikafin-abdah/'),
            ('allah-name-al-jabbar-meaning',),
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
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class SihrArticle20261228Tests(TestCase):
    SLUG = 'ma-jitum-bihi-as-sihr-tafsir'

    def test_article_published_complete_and_linked(self):
        from blog.models import Post
        post = Post.objects.get(slug=self.SLUG, status='published')
        self.assertEqual(post.category.slug, 'quran-life')
        for text in ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '/contact/', '[يونس: 81-82]',
                     '[طه: 69]', 'البخاري 2766', 'مسلم 2200',
                     '/quran/10/tajweed/', '/quran/10/81/', '/blog/ruqyah-shariyyah-self/'):
            self.assertIn(text, post.content)
        self.assertNotIn('{{a:', post.content)
        self.assertEqual(self.client.get(f'/blog/{self.SLUG}/').status_code, 200)
        for src in ('tafsir-surat-yunus-kamila', 'hell-in-the-quran'):
            self.assertIn(f'/blog/{self.SLUG}/', Post.objects.get(slug=src).content, src)


class BoostArticlesB20261229Tests(TestCase):
    ARTICLES = {
        'innama-ashku-baththi-wa-huzni-tafsir': (
            'quran-life',
            ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '[يوسف: 86]', '[يوسف: 87]',
             'البخاري (1303)', '/quran/12/tajweed/', '/quran/12/86/', '/blog/tafsir-surat-yusuf-kamila/'),
            ('tafsir-surat-yusuf-kamila', 'tafsir-surat-yusuf'),
        ),
        'they-prefer-others-over-themselves-quran-59-9': (
            'english',
            ('## Quick summary', '## Frequently asked questions', '(Quran 59:9)', '(Quran 59:8-10)',
             'al-Bukhari (3798, 4889)', '/quran/59/tajweed/', '/en/quran/59/9/',
             '/blog/surah-al-hashr-full-tafsir-english/'),
            ('surah-al-hashr-full-tafsir-english', 'kullu-man-alayha-fan-meaning-english'),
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
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_old_merged_slugs_point_to_new_articles(self):
        base = Path(settings.BASE_DIR) / 'content_seed'
        m = json.loads((base / 'merged_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(m['tafsir-ayah-innama-ashku-baththi-wa-huzni'], 'innama-ashku-baththi-wa-huzni-tafsir')
        self.assertEqual(m['wa-yuthiruna-ala-anfusihim-meaning-english'],
                         'they-prefer-others-over-themselves-quran-59-9')


class BoostArticlesB20261230Tests(TestCase):
    ARTICLES = {
        'wa-jaat-sakratu-al-mawti-bil-haqq-tafsir': (
            'quran-life',
            ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '[ق: 19]', '[ق: 16]',
             'البخاري (4449، 6510)', '/quran/50/tajweed/', '/quran/50/19/', '/blog/tafsir-surat-qaf-kamila/'),
            ('tafsir-surat-qaf-kamila', 'tafsir-ayah-innaka-mayyitun-wa-innahum-mayyitun'),
        ),
        'thumma-istawa-ila-as-samai-wahiya-dukhan-tafsir': (
            'quran-life',
            ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '[فصلت: 11]', '[النازعات: 27-31]',
             'ابن عباس', '/quran/41/tajweed/', '/quran/41/11/', '/blog/tafsir-surat-fussilat-kamila/'),
            ('tafsir-surat-fussilat-kamila', 'surat-fussilat-for-kids'),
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
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class BoostArticlesB20261231Tests(TestCase):
    ARTICLES = {
        'qul-bifadli-allahi-wa-birahmatihi-tafsir': (
            ('[يونس: 58]', '[يونس: 57]', 'البخاري (5027)', '/quran/10/tajweed/', '/quran/10/58/',
             '/blog/tafsir-surat-yunus-kamila/'),
            ('tafsir-surat-yunus-kamila', 'tafsir-surat-yunus'),
        ),
        'faman-kana-yarju-liqaa-rabbihi-tafsir': (
            ('[الكهف: 110]', '[الكهف: 103-104]', 'مسلم (2985)', '/quran/18/tajweed/', '/quran/18/110/',
             '/blog/tafsir-surat-al-kahf-kamila/'),
            ('tafsir-surat-al-kahf-kamila', 'tafsir-surat-al-kahf'),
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
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_old_merged_slug_points_to_new_article(self):
        m = json.loads((Path(settings.BASE_DIR) / 'content_seed' / 'merged_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(m['tafsir-ayah-faman-kana-yarju-liqaa-rabbih'], 'faman-kana-yarju-liqaa-rabbihi-tafsir')
        r = self.client.get('/blog/tafsir-ayah-faman-kana-yarju-liqaa-rabbih/')
        self.assertEqual(r.status_code, 301)
        self.assertTrue(r['Location'].endswith('/blog/faman-kana-yarju-liqaa-rabbihi-tafsir/'))


class BoostArticlesB20261231EveningTests(TestCase):
    SLUG = 'wa-tilka-al-ayyamu-nudawiluha-tafsir'

    def test_article_published_complete_and_linked(self):
        from blog.models import Post
        post = Post.objects.get(slug=self.SLUG, status='published')
        self.assertEqual(post.category.slug, 'quran-life')
        for text in ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '/contact/', '[آل عمران: 140]',
                     '[آل عمران: 141]', 'البخاري (3039)', 'مسلم (2999)', '/quran/3/tajweed/', '/quran/3/140/',
                     '/blog/tafsir-surat-al-imran-kamila/', '/blog/madd-al-badal/'):
            self.assertIn(text, post.content)
        self.assertNotIn('{{a:', post.content)
        self.assertEqual(self.client.get(f'/blog/{self.SLUG}/').status_code, 200)
        for src in ('tafsir-surat-al-imran-kamila', 'tafsir-ayah-waltakun-minkum-ummatun', 'tafsir-ayat-index-by-surah'):
            self.assertIn(f'/blog/{self.SLUG}/', Post.objects.get(slug=src).content, src)

    def test_old_merged_slug_points_to_new_article(self):
        m = json.loads((Path(settings.BASE_DIR) / 'content_seed' / 'merged_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(m['tafsir-ayah-tilka-al-ayyam-nudawiluha'], self.SLUG)
        r = self.client.get('/blog/tafsir-ayah-tilka-al-ayyam-nudawiluha/')
        self.assertEqual(r.status_code, 301)
        self.assertTrue(r['Location'].endswith(f'/blog/{self.SLUG}/'))


class BoostArticlesB20270101Tests(TestCase):
    ARTICLES = {
        'laqad-nasarakumu-allah-yawma-hunayn-tafsir': (
            'quran-life',
            ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '[التوبة: 25-27]', 'البخاري برقم 2864',
             'مسلم برقم 1775', '/quran/9/tajweed/', '/quran/9/25/', '/blog/hatta-idha-daqat-alayhimu-al-ard-tafsir/'),
            ('tafsir-surat-at-tawbah-kamila', 'tafsir-ayah-qul-in-kana-abaukum-wa-abnaukum', 'tafsir-ayat-index-by-surah'),
        ),
        'which-prophet-heard-the-ant-quran-27-18': (
            'english',
            ('**The short answer:**', '## Quick summary', '## Frequently asked questions', '(Quran 27:18-19)',
             'al-Bukhari (3019)', '/quran/27/tajweed/', '/en/quran/27/18/', '/blog/surah-an-naml-full-tafsir-english/'),
            ('surah-an-naml-for-kids-english', 'surah-an-naml-full-tafsir-english', 'quran-verses-explained-english-index'),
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
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_internal_links_resolve(self):
        for path in ('/quran/9/25/', '/quran/9/tajweed/', '/en/quran/27/18/', '/en/quran/27/19/', '/quran/27/tajweed/'):
            self.assertEqual(self.client.get(path).status_code, 200, path)


class BoostArticlesB20270102Tests(TestCase):
    ARTICLES = {
        'la-tahzan-inna-allaha-maana-tafsir': (
            'quran-life',
            ('## الجواب المختصر', '## جدول ملخص', '## أسئلة شائعة', '[التوبة: 40]', '[التوبة: 38-39]',
             'البخاري (3653) ومسلم (2381)', '/quran/9/tajweed/', '/quran/9/40/', '/blog/tafsir-surat-at-tawbah-kamila/'),
            ('tafsir-surat-at-tawbah-kamila', 'tafsir-surat-al-anfal', 'tafsir-ayat-index-by-surah'),
        ),
        'salamun-ala-nuhin-fil-alamin-quran-37-79': (
            'english',
            ('**The short answer:**', '## Quick summary', '## Frequently asked questions', '(Quran 37:79)',
             '(Quran 37:75-82)', 'Muslim 2709', '/quran/37/tajweed/', '/en/quran/37/79/',
             '/blog/surah-as-saffat-full-tafsir-english/'),
            ('surah-as-saffat-full-tafsir-english', 'quran-verses-explained-english-index'),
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
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_old_merged_slug_points_to_new_article(self):
        m = json.loads((Path(settings.BASE_DIR) / 'content_seed' / 'merged_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(m['tafsir-ayah-la-tahzan-inna-allaha-maana'], 'la-tahzan-inna-allaha-maana-tafsir')
        r = self.client.get('/blog/tafsir-ayah-la-tahzan-inna-allaha-maana/')
        self.assertEqual(r.status_code, 301)
        self.assertTrue(r['Location'].endswith('/blog/la-tahzan-inna-allaha-maana-tafsir/'))

    def test_internal_links_resolve(self):
        for path in ('/quran/9/40/', '/quran/9/tajweed/', '/en/quran/37/79/', '/quran/37/tajweed/'):
            self.assertEqual(self.client.get(path).status_code, 200, path)
