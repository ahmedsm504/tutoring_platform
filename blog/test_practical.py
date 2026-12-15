from pathlib import Path
from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from .models import Post
from .practical import PATHS, PRACTICE


class GuideTests(TestCase):
    def test_guides_are_linked_and_published(self):
        items = {slug for _, group in PATHS for slug in group}
        self.assertEqual(len(items), 20)
        index = self.client.get('/blog/')
        sitemap = self.client.get('/sitemap-blog.xml')
        for slug in items:
            with self.subTest(slug=slug):
                post = Post.objects.get(slug=slug)
                self.assertTrue(post.is_indexable)
                self.assertTrue(120 <= len(post.meta_description) <= 160)
                url = reverse('blog_detail', args=[slug])
                self.assertContains(index, f'href="{url}"')
                self.assertContains(sitemap, url + '</loc>')
                self.assertContains(self.client.get(url), 'data-ad-slot="2968451133"')
                self.assertContains(self.client.get(url+'amp/'), '<amp-auto-ads')
                for path in (slug+'.jpg', 'thumbs/'+slug+'.webp'):
                    self.assertTrue((Path(settings.BASE_DIR)/'static/images/blog'/path).is_file())

    def test_exercises(self):
        for source, target in PRACTICE.items():
            self.assertContains(self.client.get(f'/blog/{source}/'), f'/blog/{target}/')
        self.assertContains(self.client.get('/online-quran/saudi-arabia/'), '/blog/saudi-school-quran-routine/')

    def test_home(self):
        home = self.client.get('/')
        for part in ('reading-night', 'id="hero-video"', '?ref=home-hero', '/blog/#guides', '/level-test/'):
            self.assertContains(home, part)
