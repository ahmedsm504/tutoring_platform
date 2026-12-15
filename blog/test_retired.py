from django.test import TestCase
from django.urls import reverse
from .models import Post
from .views import RETIRED_GUIDES


class RetiredGuidesTests(TestCase):
    def test_missing_aliases_resolve_in_one_hop(self):
        for old, new in RETIRED_GUIDES.items():
            if Post.objects.published().filter(slug=old).exists():
                continue
            self.assertTrue(Post.objects.indexable().filter(slug=new).exists(), new)
            for name in ('blog_detail', 'article_amp'):
                self.assertRedirects(self.client.get(reverse(name, args=[old])),
                                     reverse(name, args=[new]), status_code=301, fetch_redirect_response=False)

    def test_original_homepage(self):
        home = self.client.get('/')
        self.assertContains(home, 'class="mushaf-frame"')
        self.assertNotContains(home, 'reading-night.svg')
