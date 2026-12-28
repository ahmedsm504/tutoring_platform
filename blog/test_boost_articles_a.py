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
