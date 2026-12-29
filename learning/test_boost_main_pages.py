"""اختبارات تحسينات صفحات العائلات الرئيسية (مهمة boost: main pages). كل تشغيل يضيف كلاسه هنا."""
import json
import re

from django.test import TestCase


def _ld(html, kind):
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        d = json.loads(m)
        if d.get('@type') == kind:
            return d
    return None


class AdhkarPagesBoostTests(TestCase):
    """الثلاثاء: صفحات الأذكار (H1 حسب البحث، خطوات، أسئلة شائعة + FAQPage، روابط مقالات، جدول الأذكار)"""

    def get(self, path):
        r = self.client.get(path, HTTP_HOST='alagme.com', secure=True)
        self.assertEqual(r.status_code, 200, path)
        return r.content.decode()

    def test_h1_matches_queries(self):
        for slug, h1 in [('morning', 'أذكار الصباح بالعداد مكتوبة كاملة'), ('evening', 'أذكار المساء بالعداد مكتوبة كاملة'),
                         ('sleep', 'أذكار النوم مع عداد مكتوبة كاملة')]:
            html = self.get(f'/adhkar/{slug}/')
            self.assertIn(h1, re.search(r'<h1>(.*?)</h1>', html, re.S).group(1))
            self.assertEqual(html.count('<h1'), 1)

    def test_faq_section_and_jsonld(self):
        from learning import adhkar
        for slug in adhkar.SLUG_ORDER:
            html = self.get(f'/adhkar/{slug}/')
            ld = _ld(html, 'FAQPage')
            self.assertIsNotNone(ld, slug)
            faq = adhkar.faq(slug)
            self.assertEqual(len(ld['mainEntity']), len(faq))
            self.assertGreaterEqual(len(faq), 4)
            self.assertEqual(html.count('"FAQPage"'), 1)
            self.assertIn('خطوة بخطوة', html)
            n = len(adhkar.items(adhkar.PAGES[slug]['items']))
            self.assertIn(str(sum(d['count'] for d in adhkar.items(adhkar.PAGES[slug]['items']))), faq[0][1])
            self.assertIn(str(n) if n > 2 else 'ذكر', faq[0][1])

    def test_faq_quotes_come_from_data_with_source(self):
        from learning import adhkar
        sleep = dict(adhkar.faq('sleep'))
        self.assertIn('متفق عليه', sleep['ما آخر ما يقال قبل النوم؟'])
        self.assertIn('رواه البخاري', sleep['ما فضل قراءة آية الكرسي عند النوم؟'])
        ev = dict(adhkar.faq('evening'))
        self.assertIn('أمسينا وأمسى الملك لله', ev['ماذا أقول في المساء بدل «أصبحنا وأصبح الملك لله»؟'])

    def test_number_wording(self):
        from learning.adhkar import _num
        self.assertEqual([_num(1), _num(2), _num(3), _num(10), _num(13)],
                         ['ذكر واحد', 'ذكران', '3 أذكار', '10 أذكار', '13 ذكرًا'])

    def test_related_articles_only_published(self):
        from blog.models import Post
        from learning import adhkar
        html = self.get('/adhkar/sleep/')
        for p in Post.objects.filter(slug__in=adhkar.ARTICLES['sleep'], status='published'):
            self.assertIn(f'/blog/{p.slug}/', html)

    def test_index_schedule_and_kids(self):
        html = self.get('/adhkar/')
        self.assertIn('جدول الأذكار اليومية', html)
        for slug in ('morning', 'evening', 'after-prayer', 'sleep'):
            self.assertIn(f'/adhkar/{slug}/', html)
        kids = self.get('/kids/adhkar/')
        self.assertIn('أذكار الأطفال اليومية', re.search(r'<h1>(.*?)</h1>', kids, re.S).group(1))
        self.assertIn('/kids/worksheets/adhkar-chart/', kids)
        self.assertIn('/adhkar/sleep/', kids)
        self.get('/kids/worksheets/adhkar-chart/')
