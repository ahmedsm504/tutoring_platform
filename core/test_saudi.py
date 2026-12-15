import json
import re
from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase

from core.edge_cache import ttl_for

PATH = '/online-quran/saudi-arabia/'
REPORT = '/admin/seo-opportunities/?market=sa'


class SaudiJourneyTests(TestCase):
    def test_landing(self):
        with patch('core.geo.visitor_country', side_effect=AssertionError):
            page = self.client.get(PATH)
        self.assertEqual(page.status_code, 200)
        self.assertGreater(ttl_for(PATH), 0)
        self.assertContains(page, 'rel="canonical" href="https://alagme.com' + PATH + '"')
        self.assertContains(page, 'تحفيظ القرآن عن بُعد في السعودية')
        self.assertContains(page, 'href="/contact/?ref=country-saudi-arabia"')
        self.assertContains(page, 'رقم المؤسسة المصري')
        self.assertContains(page, 'href="tel:+201044568181"')
        self.assertNotContains(page, 'tel:+966')
        self.assertContains(page, 'https://wa.me/201044568181?text=')
        self.assertNotContains(page, 'فبراير')
        markup = page.content.decode()
        data = [json.loads(block) for block in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', markup, re.S)]
        service = next(obj for obj in data if obj.get('@type') == 'Service')
        self.assertEqual(service['areaServed']['identifier'], 'SA')
        faq = next(obj for obj in data if obj.get('@type') == 'FAQPage')
        for item in faq['mainEntity']:
            self.assertContains(page, item['name'])
            self.assertContains(page, item['acceptedAnswer']['text'])

    def test_links(self):
        for path in ['/', '/pricing/', '/programs/nourania/', '/programs/ghiras/']:
            self.assertContains(self.client.get(path), f'href="{PATH}"')

    def test_contact(self):
        r = self.client.get('/contact/?ref=country-saudi-arabia')
        self.assertEqual(r.context['form']['country'].value(), 'السعودية')
        self.assertContains(r, 'placeholder="+966 5X XXX XXXX"')
        self.assertContains(r, 'href="tel:+201044568181"')
        self.assertNotContains(r, 'href="tel:+966')
        self.assertNotContains(self.client.get('/contact/'), '+966 5X XXX XXXX')


class SaudiReportTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.staff = get_user_model().objects.create_user('review-sa', is_staff=True, is_superuser=True)

    @patch('core.gsc.session')
    def test_country_and_periods(self, session):
        self.assertEqual(self.client.get(REPORT).status_code, 302)
        session.assert_not_called()
        self.client.force_login(self.staff)
        client = session.return_value.__enter__.return_value

        def respond(*args, **kwargs):
            payload = kwargs['json']
            self.assertEqual(payload['dimensionFilterGroups'][0]['filters'][0]['expression'], 'sau')
            dim = payload['dimensions'][0]
            start, end = [date.fromisoformat(payload[key]) for key in ('startDate', 'endDate')]
            self.assertEqual((end-start).days, 55 if dim == 'date' else 27)
            keys = {'date': str(end), 'page': 'https://alagme.com'+PATH, 'query': 'تحفيظ قرآن'}
            from unittest.mock import Mock
            response = Mock()
            response.json.return_value = {'rows': [dict(keys=[keys[dim]], clicks=3, impressions=20, position=6)]}
            if dim != 'date':
                self.assertEqual(payload['rowLimit'], 1000)
                response.json.return_value['rows'].extend([
                    dict(keys=[key], clicks=0, impressions=count, position=pos)
                    for key, count, pos in [('أ', 65, 8), ('ب', 120, 5), ('ج', 49, 7), ('د', 150, 32)]
                ])
            return response
        client.post.side_effect = respond
        r = self.client.get(REPORT)
        self.assertContains(r, 'تحفيظ قرآن')
        self.assertContains(r, PATH)
        self.assertEqual(r.context['tables'][0][1][0]['ctr'], 15)
        for _, rows in r.context['tables'][3:5]:
            self.assertEqual([row['label'] for row in rows], ['ب', 'أ'])
        self.assertContains(r, 'فرص تحسين النقرات في السعودية')
        self.assertContains(r, 'data-label="متوسط الترتيب"')
        self.assertEqual(r.context['tables'][0][1][1]['days'], 0)
        self.client.get(REPORT)
        self.assertEqual(client.post.call_count, 3)

    @patch('core.gsc.session', side_effect=RuntimeError('unavailable'))
    def test_access_and_failure(self, session):
        self.staff.is_superuser = False
        self.staff.save()
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(REPORT).status_code, 403)
        session.assert_not_called()
        self.staff.is_superuser = True
        self.staff.save()
        self.assertContains(self.client.get(REPORT), 'تعذّر جلب')
