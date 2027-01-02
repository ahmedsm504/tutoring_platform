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


class KidsWorksheetsBoostTests(TestCase):
    """الأربعاء: أوراق عمل السور بصيغة البحث «سورة X للأطفال مكتوبة»، وأسئلة شائعة من بيانات المصحف + FAQPage،
    وسؤالا «في أي شهر يأتي عيد الأضحى» و«كم ركعة في صلاة العيد» في بنك الأسئلة"""
    PATHS = ['/kids/worksheets/surat-al-fatihah/', '/kids/worksheets/surat-al-humazah/', '/kids/worksheets/surat-an-nas/',
             '/kids/worksheets/surat-al-maun/']

    def setUp(self):
        from django.test import Client
        self.c = Client(HTTP_HOST='alagme.com')

    def test_h1_and_intro_match_queries(self):
        from learning import quran
        for p in self.PATHS:
            html = self.c.get(p, secure=True).content.decode()
            h1 = re.search(r'<h1>(.*?)</h1>', html, re.S).group(1)
            self.assertRegex(h1, r'^سورة \S+( \S+)? للأطفال مكتوبة: ورقة عمل للطباعة$', p)
            self.assertIn('مكتوبة كاملة بالتشكيل', html)
        info = quran.index()[103]
        html = self.c.get('/kids/worksheets/surat-al-humazah/', secure=True).content.decode()
        self.assertIn(f'({info["count"]} آيات، مكية)', html)

    def test_faq_from_mushaf_data_and_jsonld(self):
        from learning import quran
        idx = quran.index()
        for p in self.PATHS:
            html = self.c.get(p, secure=True).content.decode()
            ld = _ld(html, 'FAQPage')
            self.assertIsNotNone(ld, p)
            self.assertEqual(html.count('"FAQPage"'), 1)
            self.assertEqual(len(ld['mainEntity']), 3)
            for q in ld['mainEntity']:  # كل سؤال في الـ JSON-LD ظاهر في الصفحة
                self.assertIn(f'<summary>{q["name"]}</summary>', html)
        html = self.c.get('/kids/worksheets/surat-an-nas/', secure=True).content.decode()
        self.assertIn(f'سورة الناس {idx[113]["count"]} آيات، وهي سورة مكية، وترتيبها 114 في المصحف.', html)
        self.assertIn('آخر سورة في المصحف، والسورة التي قبلها سورة الفلق', html)
        html = self.c.get('/kids/worksheets/surat-al-fatihah/', secure=True).content.decode()
        self.assertIn('أول سورة في المصحف، والسورة التي بعدها سورة البقرة', html)
        html = self.c.get('/kids/worksheets/surat-al-maun/', secure=True).content.decode()
        self.assertIn('قبلها في المصحف سورة قريش، وبعدها سورة الكوثر', html)

    def test_general_sheets_unchanged(self):
        html = self.c.get('/kids/worksheets/prayer-chart/', secure=True).content.decode()
        self.assertIsNone(_ld(html, 'FAQPage'))
        self.assertNotIn('ws-faq-h', html)

    def test_surah_page_links_with_search_wording(self):
        html = self.c.get('/quran/104/', secure=True).content.decode()
        self.assertIn('href="/kids/worksheets/surat-al-humazah/"', html)
        self.assertIn('سورة الهمزة للأطفال مكتوبة: ورقة عمل للطباعة', html)

    def test_eid_questions_in_bank(self):
        from learning import qbank
        hajj = {q['q']: q for q in qbank.topic('hajj-eid')['questions']}
        q = hajj['في أي شهر هجري يأتي عيد الأضحى؟']
        self.assertEqual(q['right'], 'ذو الحجة')
        self.assertEqual(q['id'], 'qb-hajj-eid-8')  # نفس الـ id: نجوم الطفل القديمة محفوظة
        worship = qbank.topic('worship')['questions']
        self.assertEqual(worship[-1]['q'], 'كم ركعة في صلاة العيد؟')
        self.assertEqual(worship[-1]['right'], 'ركعتان')
        self.assertIn('رواه البخاري ومسلم', worship[-1]['why'])
        html = self.c.get('/kids/questions/worship/', secure=True).content.decode()
        self.assertIn('كم ركعة في صلاة العيد؟', html)


class JuzTafsirPagesBoostTests(TestCase):
    """الخميس: صفحات الأجزاء (H1 بصيغة «الجزء X من القرآن الكريم مكتوب»، تكبير الخط، أسئلة من بيانات المصحف + FAQPage،
    روابط ملخص الجزء)، وفهرس الأجزاء (أسماؤها بالترتيب + FAQPage)، وزر «تفسير السورة للأطفال» في صفحات التفسير"""

    def get(self, path):
        r = self.client.get(path, HTTP_HOST='alagme.com', secure=True)
        self.assertEqual(r.status_code, 200, path)
        return r.content.decode()

    def test_juz_h1_title_untouched_and_font_control(self):
        html = self.get('/quran/juz/6/')
        self.assertEqual(html.count('<h1'), 1)
        self.assertIn('الجزء السادس من القرآن الكريم مكتوب كامل', re.search(r'<h1>(.*?)</h1>', html, re.S).group(1))
        self.assertIn('الجزء السادس من القرآن الكريم مكتوب كامل بالتشكيل', re.search(r'<title>(.*?)</title>', html, re.S).group(1))
        self.assertIn('class="jz-fs"', html)
        self.assertIn('aria-label="تكبير الخط"', html)
        self.assertIn('جزء عمّ', re.search(r'<h1>(.*?)</h1>', self.get('/quran/juz/30/'), re.S).group(1))

    def test_juz_faq_matches_mushaf_data(self):
        from learning import ayah, juz_info
        total = 0
        for j in range(1, 31):
            d = ayah.juz(j)
            faq = juz_info.faq(j)
            self.assertEqual(len(faq), 4)
            self.assertIn(f'من صفحة {d["pages"][0]} إلى صفحة {d["pages"][1]}', faq[1][1])
            for g in d['segs']:
                self.assertIn(g['name'], faq[2][1])
            total += len(juz_info.sajdas(j))
        self.assertEqual(total, 15)   # سجدات التلاوة في مصحف المدينة
        self.assertEqual(juz_info.sajdas(17), [(22, 'الحج', 18), (22, 'الحج', 77)])
        self.assertTrue(juz_info.faq(6)[3][1].startswith('لا،'))
        self.assertIn('110 آيات', juz_info.faq(6)[1][1])
        self.assertIn('سورتين', juz_info.faq(1)[2][1])
        self.assertIn('من سورة المائدة الآية 82', juz_info.faq(6)[0][1])

    def test_juz_faq_jsonld_equals_visible_text(self):
        from learning import juz_info
        for j in (1, 14, 30):
            html = self.get(f'/quran/juz/{j}/')
            ld = _ld(html, 'FAQPage')
            self.assertIsNotNone(ld, j)
            self.assertEqual([q['name'] for q in ld['mainEntity']], [q for q, _ in juz_info.faq(j)])
            for q, a in juz_info.faq(j):
                self.assertIn(f'<summary>{q}</summary>', html)
            self.assertEqual(html.count('"FAQPage"'), 1)

    def test_juz_links_only_published_articles(self):
        from blog.models import Post
        html = self.get('/quran/juz/6/')
        for slug in ('juz-6-themes-and-summary', 'quran-30-juz-complete-guide'):
            if Post.objects.indexable().filter(slug=slug).exists():
                self.assertIn(f'href="/blog/{slug}/"', html)
        Post.objects.filter(slug='juz-6-themes-and-summary').update(status='draft')
        self.assertNotIn('href="/blog/juz-6-themes-and-summary/"', self.get('/quran/juz/6/'))

    def test_juz_index_faq(self):
        html = self.get('/quran/juz/')
        self.assertIn('أجزاء القرآن الكريم الثلاثون مكتوبة وأسماؤها بالترتيب', html)
        ld = _ld(html, 'FAQPage')
        self.assertEqual(ld['mainEntity'][0]['name'], 'كم جزء في القرآن الكريم؟')
        self.assertIn('604 صفحات', ld['mainEntity'][0]['acceptedAnswer']['text'])
        self.assertIn('60 حزبًا', html)

    def test_tafsir_kids_button(self):
        from learning import quran
        kids = quran.kids_articles()
        for n in (19, 85, 108):
            html = self.get(f'/quran/{n}/tafsir/')
            if n in kids:
                self.assertIn(f'href="{kids[n][0]}"', html)
                self.assertIn(f'تفسير سورة {quran.surah_name(n)} للأطفال', html)


class CoursesHifzDaysBoostTests(TestCase):
    """الجمعة: أيام كورسات حفظ الأجزاء (H1 بصيغة «حفظ سورة X بسهولة»، خطة السورة بالأيام، تربيط المقطع بما قبله
    من نص المصحف)، وعنوان الأيام غير المفهرسة من غير «اليوم N» مكرر، وأسئلة نور البيان (مكتوب؟ للمعلمات؟)"""

    def get(self, path):
        r = self.client.get(path, HTTP_HOST='alagme.com', secure=True)
        self.assertEqual(r.status_code, 200, path)
        return r.content.decode()

    def h1(self, html):
        self.assertEqual(html.count('<h1'), 1)
        return re.search(r'<h1>(.*?)</h1>', html, re.S).group(1)

    def test_h1_matches_hifz_queries(self):
        for path, h1 in [('/courses/juz-tabarak/day-13/', 'حفظ سورة الجن بسهولة: الآيات 1–15'),
                         ('/courses/juz-tabarak/day-12/', 'حفظ سورة المزمل بسهولة: الآية 20'),
                         ('/courses/juz-amma/day-16/', 'حفظ سورة الشمس بسهولة بالصوت'),
                         ('/courses/juz-amma/day-1/', 'حفظ سورة الناس وسورة الفلق بسهولة'),
                         ('/courses/juz-qad-sami/day-3/', 'حفظ سورة الطلاق بسهولة: الآيات 1–3')]:
            self.assertEqual(self.h1(self.get(path)), h1, path)
        # أيام المراجعة وباقي الكورسات زي ما هي
        self.assertIn('مراجعة', self.h1(self.get('/courses/juz-tabarak/day-15/')))
        self.assertNotIn('حفظ سورة', self.h1(self.get('/courses/makharij/day-3/')))

    def test_plan_lists_days_and_links_segments_from_mushaf(self):
        from learning import quran
        html = self.get('/courses/juz-tabarak/day-14/')
        plan = re.search(r'<aside class="crs-plan".*?</aside>', html, re.S).group(0)
        self.assertIn('مقسومة في الكورس على يومين', plan)
        self.assertIn('href="/courses/juz-tabarak/day-13/"', plan)
        self.assertIn('(درس النهارده)', plan)
        self.assertIn(dict(quran.verses(72, 15, 15))[15], plan)
        self.assertIn(dict(quran.verses(72, 16, 16))[16], plan)
        self.assertIn('href="/quran/72/"', plan)
        self.assertIn('href="/quran/review/"', plan)
        # سورة المجادلة على 4 أيام، والسورة الكاملة في يوم واحد من غير تربيط
        self.assertIn('على 4 أيام', self.get('/courses/juz-qad-sami/day-24/'))
        shams = re.search(r'<aside class="crs-plan".*?</aside>', self.get('/courses/juz-amma/day-16/'), re.S).group(0)
        self.assertIn('بتحفظها كاملة في درس النهارده', shams)
        self.assertIn('15 آية', shams)
        self.assertNotIn('تربيط المقطع', shams)
        self.assertNotIn('crs-plan', self.get('/courses/juz-tabarak/day-15/'))

    def test_noindex_day_title_not_doubled_and_kept_titles(self):
        html = self.get('/courses/juz-tabarak/day-14/')
        title = re.search(r'<title>(.*?)</title>', html, re.S).group(1)
        self.assertEqual(title.count('اليوم 14'), 1)
        # عنوان الأيام المفهرسة (تجربة عنوان شغالة) متغيرش
        self.assertIn('طريقة حفظ سورة الجن', self.get('/courses/juz-tabarak/day-13/'))

    def test_noor_al_bayan_faq(self):
        html = self.get('/courses/noor-al-bayan/')
        faq = _ld(html, 'FAQPage')
        names = [q['name'] for q in faq['mainEntity']]
        self.assertIn('ينفع كورس نور البيان للمعلمات؟', names)
        self.assertIn('هل الدروس مكتوبة ولا فيديو؟', names)
        self.assertIn('مش إجازة ولا ترخيص تدريس', html)


class EnglishSurahPagesBoostTests(TestCase):
    """/en/quran/N/: H1 «Surah X in English»، أسئلة شائعة من بيانات المصحف + FAQPage، وروابط التفسير الإنجليزي."""

    def _get(self, n):
        from django.core.cache import cache
        cache.clear()
        r = self.client.get(f'/en/quran/{n}/', HTTP_HOST='alagme.com', secure=True)
        self.assertEqual(r.status_code, 200)
        return r.content.decode()

    def test_h1_and_title_use_search_wording(self):
        h = self._get(112)
        self.assertIn('<h1>Surah Al-Ikhlas in English: Translation and Meaning</h1>', h)
        self.assertIn('سورة الإخلاص', h)
        self.assertIn('with 4 verses', h)
        self.assertRegex(self._get(105), r'<title>Surah Al-Fil in English: Translation, Meaning')

    def test_faq_from_mushaf_data_and_jsonld_matches(self):
        h = self._get(22)
        ld = _ld(h, 'FAQPage')
        self.assertIsNotNone(ld)
        answers = {q['name']: q['acceptedAnswer']['text'] for q in ld['mainEntity']}
        self.assertEqual(answers['How many verses are in Surah Al-Hajj?'][:32], 'Surah Al-Hajj has 78 verses (aya')
        self.assertIn('verses 18 and 77', answers['Is there a sajdah (prostration of recitation) in Surah Al-Hajj?'])
        self.assertIn('Medinan', answers['Is Surah Al-Hajj Meccan or Medinan?'])
        self.assertIn('after Surah Al-Anbiya', answers['Where does Surah Al-Hajj come in the Quran?'])
        faq_html = re.search(r'<section class="eq-faq".*?</section>', h, re.S).group(0)
        self.assertEqual(re.findall(r'<summary>(.*?)</summary>', faq_html), [q['name'] for q in ld['mainEntity']])
        self.assertIn('is on page 604', _ld(self._get(112), 'FAQPage')['mainEntity'][4]['acceptedAnswer']['text'])
        self.assertIn('No. There is no prostration', self._get(1))
        self.assertIn('the last surah of the Quran', self._get(114))

    def test_first_verse_answer_only_with_translation(self):
        from unittest import mock
        self.assertNotIn('first verse of Surah Al-Ikhlas in English', self._get(112))
        with mock.patch('learning.ayah.has_translation', return_value=True), \
                mock.patch('learning.ayah.translation', side_effect=lambda s, a: f'T{s}:{a}'):
            h = self._get(112)
        self.assertIn('What is the first verse of Surah Al-Ikhlas in English?', h)
        self.assertIn('“T112:1”', h)
        self.assertIn('Read the full English translation of every verse', h)

    def test_links_to_published_english_articles_only(self):
        from blog.models import Post
        from django.contrib.auth import get_user_model
        u = get_user_model().objects.create(username='boost-en-surah')
        Post.objects.filter(slug__in=['surah-al-ikhlas-full-tafsir-english', 'surah-al-ikhlas-for-kids-english']).delete()
        Post.objects.create(title='Ikhlas tafsir EN', slug='surah-al-ikhlas-full-tafsir-english', author=u,
                            content='x', status='published')
        Post.objects.create(title='Ikhlas kids draft', slug='surah-al-ikhlas-for-kids-english', author=u,
                            content='x', status='draft')
        h = self._get(112)
        self.assertIn('href="/blog/surah-al-ikhlas-full-tafsir-english/"', h)
        self.assertNotIn('surah-al-ikhlas-for-kids-english', h)
        self.assertIn('href="/quran/112/tafsir/"', h)
