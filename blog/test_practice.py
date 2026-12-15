from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import Post
from .reading_practice import PRACTICE


class PracticeTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def test_all_reading_paths(self):
        slugs = set(PRACTICE) | {v['slug'] for v in PRACTICE.values()}
        actual = set(Post.objects.indexable().filter(slug__in=slugs).values_list('slug', flat=True))
        self.assertEqual(actual, slugs)
        for slug, exercise in PRACTICE.items():
            self.assertNotEqual(slug, exercise['slug'])

    def test_practice_and_trial(self):
        for name in ('blog_detail', 'article_amp'):
            page = self.client.get(reverse(name, args=['madd-types-tajweed']))
            self.assertContains(page, 'class="reading-practice"', count=1)
            self.assertContains(page, 'href="/blog/madd-al-badal/"')
            if name == 'blog_detail':
                self.assertContains(page, 'data-cta="saudi" href="/online-quran/saudi-arabia/"')
                self.assertContains(page, 'data-cta="end"')
