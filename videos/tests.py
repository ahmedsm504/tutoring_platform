from django.test import TestCase


class OldVideoSlugRedirectTests(TestCase):
    """روابط الفيديوهات القديمة بالعربي بتتحول 301 للروابط الجديدة بدل 404"""

    def test_old_arabic_slug_301s_to_new_slug(self):
        r = self.client.get('/videos/علم-يفهم-أثر-يبقى/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], '/videos/first-quran-class-free-trial/')
        self.assertEqual(self.client.get('/videos/no-such-video/').status_code, 404)

    def test_robots_blocks_tracking_params(self):
        robots = self.client.get('/robots.txt').content.decode()
        for p in ('/contact/?', '/*?*kh=', '/*?*years='):
            self.assertIn(f'Disallow: {p}', robots)
        self.assertNotIn('Disallow: /blog/category/', robots)
