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


class PromoShortsDec2026Tests(TestCase):
    """الـ10 فيديوهات القصيرة (19 ديسمبر 2026): كل واحد ليه صفحة بعنوان مختلف وفي خريطة الفيديوهات"""

    IDS = ['oHt-6FbMxng', 'cJcEf4FaZXE', 'ih2npFvmznU', 'rnFUwzE0pfw', 'ynNcFhkVSpQ',
           'FWmrtbhjcwk', 'xchV1Ljwo1g', 'Y1ye_YTAZ98', 'tkdyr3oxf0s', 'x8zWWce9uzg']

    def test_shorts_have_their_own_pages(self):
        from videos.models import Video
        vids = list(Video.objects.filter(youtube_id__in=self.IDS))
        self.assertEqual(len(vids), 10)
        self.assertEqual(len({v.title for v in vids}), 10)
        self.assertTrue(all(v.is_short and v.is_published and v.related_post_id for v in vids))
        r = self.client.get('/videos/quran-learning-journey-short-1/')
        self.assertContains(r, 'oHt-6FbMxng')
        self.assertContains(r, '"@type":"VideoObject"')
        self.assertContains(r, '/blog/free-trial-quran-class-guide/')
        sm = self.client.get('/sitemap-videos.xml').content.decode()
        for n in (1, 10):
            self.assertIn(f'/videos/quran-learning-journey-short-{n}/', sm)
        self.assertContains(self.client.get('/videos/'), 'x8zWWce9uzg')
