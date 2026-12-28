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
