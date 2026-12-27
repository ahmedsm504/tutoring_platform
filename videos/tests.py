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
        for p in ('/*?*kh=', '/*?*years=', '/hit/', '/contact/start/'):
            self.assertIn(f'Disallow: {p}', robots)
        self.assertNotIn('Disallow: /blog/category/', robots)
        # روابط الحجز بباراميترات مفتوحة عشان جوجل يشوف الـ canonical («مفهرسة رغم حظرها» في Search Console)
        for p in ('/contact/?', '/en/contact/?', '/fr/contact/?'):
            self.assertNotIn(f'Disallow: {p}', robots)
        self.assertIn('Allow: /accounts/contact/', robots)
        r = self.client.get('/contact/?program=hifz&ref=surah-1&note=x')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, '<link rel="canonical" href="https://alagme.com/contact/">')

    def test_old_video_slug_spelling_variants_redirect(self):
        for old in ('/videos/علم-يفهم-أثر-يبقي/', '/videos/ربما-تأخر-ما-تتمناهلكن-الله-لا-يؤخر-العطاء-إلا-لخير/'):
            r = self.client.get(old)
            self.assertEqual(r.status_code, 301, old)
        self.assertEqual(self.client.get('/videos/علم-يفهم-أثر-يبقي/')['Location'], '/videos/first-quran-class-free-trial/')


class PromoShortsDec2026Tests(TestCase):
    """الفيديوهات القصيرة (19 ديسمبر 2026): كل واحد ليه صفحة بموضوعه وزرار للصفحة اللي بيشرحها"""

    IDS = ['oHt-6FbMxng', 'cJcEf4FaZXE', 'ih2npFvmznU', 'rnFUwzE0pfw', 'ynNcFhkVSpQ',
           'FWmrtbhjcwk', 'xchV1Ljwo1g', 'Y1ye_YTAZ98', 'tkdyr3oxf0s', 'x8zWWce9uzg']

    def test_shorts_have_their_own_pages(self):
        from videos.models import Video
        live = list(Video.objects.filter(youtube_id__in=self.IDS, is_published=True))
        self.assertEqual(len(live), 9)   # rnFUwzE0pfw نسخة مكررة من فيديو رمضان
        self.assertEqual(len({v.title for v in live}), 9)
        self.assertTrue(all(v.is_short and v.page_url and v.transcript and v.related_post_id for v in live))
        r = self.client.get('/videos/kids-daily-adhkar-page/')
        self.assertContains(r, 'oHt-6FbMxng')
        self.assertContains(r, '"@type":"VideoObject"')
        self.assertContains(r, '"duration":"PT1M3S"')
        self.assertContains(r, 'href="/kids/adhkar/"')
        self.assertContains(r, 'أهم ما في الفيديو')
        sm = self.client.get('/sitemap-videos.xml').content.decode()
        self.assertIn('/videos/friday-family-quran-quiz/', sm)
        self.assertNotIn('quran-learning-journey-short', sm)
        self.assertNotIn('rnFUwzE0pfw', self.client.get('/videos/').content.decode())

    def test_first_slugs_redirect_to_topic_slugs(self):
        r = self.client.get('/videos/quran-learning-journey-short-4/')
        self.assertEqual((r.status_code, r['Location']), (301, '/videos/ramadan-page-khatma-plans-kids/'))
        r = self.client.get('/videos/quran-learning-journey-short-8/')
        self.assertEqual((r.status_code, r['Location']), (301, '/videos/quran-tasmee-recite-from-memory/'))
        for path in ('/kids/adhkar/', '/ramadan/', '/quran/juz-amma-challenge/', '/quran/certificate/',
                     '/quran/for-kids/', '/kids/adab/', '/quran/tasmee/', '/kids/nawawi/', '/quiz/'):
            self.assertEqual(self.client.get(path).status_code, 200, path)


class PageVideoCardTests(TestCase):
    """«فيديو قصير يشرح الصفحة»: الصفحة اللي ليها فيديو (page_url) بيظهر في آخرها كارت للفيديو"""

    def setUp(self):
        from django.core.cache import cache
        cache.clear()

    def test_tool_page_shows_its_video(self):
        r = self.client.get('/kids/adhkar/')
        self.assertContains(r, 'class="pv-card" href="/videos/kids-daily-adhkar-page/"')
        self.assertContains(self.client.get('/quran/tasmee/'), 'href="/videos/quran-tasmee-recite-from-memory/"')
        self.assertNotContains(self.client.get('/videos/'), 'class="pv-card"')

    def test_admin_change_shows_up_right_away(self):
        from videos.models import Video
        self.client.get('/quran/khatma/')   # يملا الكاش
        v = Video.objects.get(slug='ramadan-page-khatma-plans-kids')
        v.page_url = '/quran/khatma/'
        v.save()
        self.assertContains(self.client.get('/quran/khatma/'), 'href="/videos/ramadan-page-khatma-plans-kids/"')

