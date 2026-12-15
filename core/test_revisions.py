from datetime import datetime, timedelta
from importlib import import_module
from unittest.mock import patch

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase

from accounts.models import TrialBooking
from blog.models import Post, SearchRevision
from core.models import SerpTitleTest
from core.search_revision_report import PACIFIC

URL = '/admin/seo-opportunities/?report=snippets'


class SearchRevisionTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.user = get_user_model().objects.create_user('measure', is_staff=True, is_superuser=True)
        self.client.force_login(self.user)

    def test_safe_reapply(self):
        migration = import_module('blog.migrations.0179_search_snippets')
        self.assertEqual(SearchRevision.objects.count(), 26)
        for row in SearchRevision.objects.all():
            self.assertLessEqual(len(row.title), 60)
            self.assertTrue(120 <= len(row.description) <= 160)
        migration.restore_snippets(apps, None)
        a, b, c = Post.objects.filter(slug__in=migration.EDITS)[:3]
        Post.objects.filter(pk=a.pk).update(meta_description='تعديل يدوي')
        Post.objects.filter(pk=b.pk).update(serp_title='عنوان خاص')
        SerpTitleTest.objects.create(post=c, query='test', old_title=c.title, new_title='test')
        migration.apply_snippets(apps, None)
        self.assertEqual(SearchRevision.objects.count(), 23)
        self.assertFalse(SearchRevision.objects.filter(post__in=[a,b,c]).exists())

    @patch('core.gsc.session')
    def test_restrictions_and_waiting(self, session):
        self.assertContains(self.client.get(URL), 'ننتظر أول يوم')
        self.user.is_superuser = False
        self.user.save()
        self.assertEqual(self.client.get(URL).status_code, 403)
        session.assert_not_called()

    @patch('core.gsc.session')
    def test_comparison(self, session):
        launch = datetime(2026, 10, 12, 13, tzinfo=PACIFIC)
        SearchRevision.objects.update(published_at=launch)
        client = session.return_value.__enter__.return_value
        path = '/blog/makharij-al-huruf/'
        for offset, source, complete in [(0,'google',True), (3,'google',True), (2,'google',False), (4,'google_ads',True)]:
            booking = TrialBooking.objects.create(source=source, country='السعودية', landing_page=path,
                                                  is_complete=complete)
            TrialBooking.objects.filter(pk=booking.pk).update(created_at=launch+timedelta(days=offset))
        client.post.return_value.json.return_value = {'rows': [
            {'keys': ['https://alagme.com'+path], 'impressions': 400, 'clicks': 8}]}
        with patch('core.gsc.performance_period', return_value=(None, launch.date()+timedelta(days=37))):
            page = self.client.get(URL+'&market=sa')
            self.assertContains(page, 'مخارج الحروف')
            self.client.get(URL+'&market=sa')
        self.assertEqual(client.post.call_count, 2)
        first, last = [call.kwargs['json'] for call in client.post.call_args_list]
        self.assertEqual(first['endDate'], '2026-10-11')
        self.assertEqual(last['startDate'], '2026-10-13')
        self.assertEqual(last['endDate'], '2026-11-09')
        self.assertEqual(last['dimensionFilterGroups'][0]['filters'][1]['expression'], 'sau')
        before, after = page.context['results']['periods']
        self.assertEqual(before['total']['bookings'], 0)
        self.assertEqual(after['total'], dict(clicks=8, impressions=400, ctr=2, bookings=1))
