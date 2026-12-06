import glob
import os
from collections import Counter
from types import SimpleNamespace
from unittest import mock

from django.conf import settings
from django.test import TestCase

from . import tajweed
from .models import CourseCertificate

FINAL = '/tajweed-course/final-test/'
ISSUE = '/tajweed-course/certificate/'


def correct_answers(wrong=0):
    """إجابات الاختبار النهائي؛ wrong = عدد الأسئلة اللي تتجاوب غلط"""
    out = {}
    for i, les in enumerate(l for l in tajweed.lessons() if l['kind'] == 'lesson'):
        q = les['quiz'][tajweed.FINAL_Q]
        a = q['answer'] if i >= wrong else (q['answer'] + 1) % len(q['options'])
        out['q_' + q['id']] = str(a)
    return out


class CourseContentTests(TestCase):
    def test_thirty_lessons_valid(self):
        ls = tajweed.lessons()
        self.assertEqual([l['n'] for l in ls], list(range(1, 31)))
        articles = {os.path.basename(f).split('_', 1)[1][:-4]
                    for f in glob.glob(os.path.join(settings.BASE_DIR, 'content_seed', 'articles', '*.txt'))}
        for les in ls:
            expected = {'lesson': 3, 'review': 5, 'final': 0}[les['kind']]
            self.assertEqual(len(les['quiz']), expected, les['n'])
            self.assertNotIn('{{a:', les['body'])
            self.assertTrue(les['title'] and les['goal'])
            for ex in les['examples']:
                self.assertTrue(any(marked for _, marked in ex['tokens']), (les['n'], ex['s'], ex['a']))
                self.assertTrue(ex['audio'].startswith('https://everyayah.com/'))
            for slug, _ in les['more']:
                self.assertIn(slug, articles, les['n'])
            for q in les['quiz']:
                self.assertEqual(len(set(q['options'])), len(q['options']))
                self.assertTrue(0 <= q['answer'] < len(q['options']))
        self.assertEqual(len(tajweed.final_questions()), 26)

    def test_answers_not_always_first(self):
        spread = Counter(q['answer'] for les in tajweed.lessons() for q in les['quiz'])
        self.assertGreater(len(spread), 2)
        self.assertLess(max(spread.values()), 45)

    def test_grade(self):
        pct, review, right, total = tajweed.grade({k[2:]: v for k, v in correct_answers().items()})
        self.assertEqual((pct, right, total, review), (100, 26, 26, []))
        pct, review, *_ = tajweed.grade({k[2:]: v for k, v in correct_answers(wrong=9).items()})
        self.assertLess(pct, tajweed.PASS_MARK)
        self.assertEqual(len(review), 9)


class CoursePagesTests(TestCase):
    def test_landing_indexable(self):
        r = self.client.get('/tajweed-course/')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, 'rel="canonical" href="https://alagme.com/tajweed-course/"')
        self.assertContains(r, '"@type":"Course"')
        self.assertContains(r, '/tajweed-course/day-1/')
        self.assertContains(r, '/tajweed-course/day-30/')
        self.assertContains(r, 'ref=course-landing')

    def test_lessons_render_noindex(self):
        for n in (1, 7, 18, 29, 30):
            r = self.client.get(f'/tajweed-course/day-{n}/')
            self.assertEqual(r.status_code, 200, n)
            self.assertContains(r, 'content="noindex, follow"')
            self.assertContains(r, f'ref=course-day-{n}')
        r = self.client.get('/tajweed-course/day-1/')
        self.assertContains(r, 'id="crs-quiz-data"')
        self.assertContains(r, '<mark>')
        self.assertContains(r, 'class="qv"')  # الآية في الشرح بخط المصحف
        self.assertContains(self.client.get('/tajweed-course/day-30/'), FINAL)
        self.assertEqual(self.client.get('/tajweed-course/day-31/').status_code, 404)
        self.assertEqual(self.client.get('/tajweed-course/day-0/').status_code, 404)

    def test_sitemap_has_landing_only(self):
        r = self.client.get('/sitemap.xml')
        self.assertContains(r, 'https://alagme.com/tajweed-course/</loc>')
        self.assertNotContains(r, '/tajweed-course/day-')

    def test_final_test_hides_answers(self):
        r = self.client.get(FINAL)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'type="radio"', count=26 * 3)
        self.assertNotContains(r, 'crs-quiz-data')

    @mock.patch('accounts.notifications.send_admin_notification')
    def test_pass_and_certificate(self, notify):
        r = self.client.post(FINAL, correct_answers())
        self.assertContains(r, 'مبروك')
        self.assertContains(r, 'action="/tajweed-course/certificate/"')
        r = self.client.post(ISSUE, {'name': 'مريم أحمد', 'phone': '+966 50 000 0000', 'gender': 'f', 'contact_ok': '1',
                                     'country': 'السعودية'})
        cert = CourseCertificate.objects.get()
        self.assertRedirects(r, f'/tajweed-course/certificate/{cert.code}/')
        self.assertEqual((cert.score, cert.contact_ok, cert.gender), (100, True, 'f'))
        notify.assert_called_once()
        page = self.client.get(cert.get_absolute_url())
        self.assertContains(page, 'مريم أحمد')
        self.assertContains(page, 'أتمّت')
        self.assertContains(page, 'noindex')
        self.assertContains(page, 'ref=course-certificate')
        self.assertEqual(self.client.get(f'/tajweed-course/certificate/{cert.code.lower()}/').status_code, 200)
        # النجاح بيتستخدم مرة واحدة
        self.assertRedirects(self.client.post(ISSUE, {'name': 'حد تاني', 'phone': '0100000000'}), FINAL)
        self.assertEqual(CourseCertificate.objects.count(), 1)

    def test_fail_shows_lessons_to_review(self):
        r = self.client.post(FINAL, correct_answers(wrong=10))
        self.assertContains(r, 'محتاج 70%')
        self.assertContains(r, '/tajweed-course/day-')
        self.assertRedirects(self.client.post(ISSUE, {'name': 'أحمد', 'phone': '0100000000'}), FINAL)
        self.assertFalse(CourseCertificate.objects.exists())

    def test_certificate_form_validation_and_honeypot(self):
        self.client.post(FINAL, correct_answers(wrong=2))
        r = self.client.post(ISSUE, {'name': 'أ', 'phone': '12', 'email': 'x@'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'اكتب رقم واتساب صحيح')
        self.assertContains(r, 'الإيميل مش صحيح')
        self.assertFalse(CourseCertificate.objects.exists())
        self.assertRedirects(self.client.post(ISSUE, {'name': 'روبوت', 'phone': '0100000000', 'website': 'x'}),
                             '/tajweed-course/', fetch_redirect_response=False)
        self.assertFalse(CourseCertificate.objects.exists())

    def test_unknown_certificate_404(self):
        self.assertEqual(self.client.get('/tajweed-course/certificate/NOPE1234/').status_code, 404)


class CourseLinksTests(TestCase):
    def test_tools_in_article_ctas(self):
        from blog.cta import tools_for
        post = SimpleNamespace(title='أحكام الإدغام', slug='idgham')
        self.assertEqual(tools_for(post, 'tajweed')[0][0], '/tajweed-course/')
        self.assertEqual(tools_for(post, 'hifz')[0][0], '/quran/tasmee/')

    def test_home_and_footer_link_course(self):
        r = self.client.get('/')
        self.assertContains(r, '/tajweed-course/')
        self.assertContains(r, '/quran/tasmee/')


# ---------------- النسخة الإنجليزي (/en/tajweed-course/) ----------------
EN_FINAL = '/en/tajweed-course/final-test/'
EN_ISSUE = '/en/tajweed-course/certificate/'


def correct_answers_en(wrong=0):
    out = {}
    for i, les in enumerate(l for l in tajweed.lessons('en') if l['kind'] == 'lesson'):
        q = les['quiz'][tajweed.FINAL_Q]
        a = q['answer'] if i >= wrong else (q['answer'] + 1) % len(q['options'])
        out['q_' + q['id']] = str(a)
    return out


class EnglishCourseContentTests(TestCase):
    def test_english_lessons_mirror_the_arabic_course(self):
        """نفس الأيام والأمثلة والآيات وعدد الأسئلة والاختيارات، عشان النسختين يفضلوا متطابقين"""
        import re

        from .tajweed_lessons import LESSONS as AR, WEEKS as AR_WEEKS
        from .tajweed_lessons_en import LESSONS as EN, WEEKS as EN_WEEKS
        self.assertEqual([w[1:] for w in EN_WEEKS], [w[1:] for w in AR_WEEKS])
        mac = re.compile(r'\{\{a:\d+:\d+(?:-\d+)?\}\}')
        self.assertEqual(len(AR), len(EN))
        for a, e in zip(AR, EN):
            self.assertEqual((a['n'], a['kind']), (e['n'], e['kind']))
            self.assertEqual([x[:3] for x in a['examples']], [x[:3] for x in e['examples']], e['n'])
            self.assertEqual(sorted(mac.findall(a['body'])), sorted(mac.findall(e['body'])), e['n'])
            self.assertEqual([len(q[1]) for q in a['quiz']], [len(q[1]) for q in e['quiz']], e['n'])
            for text in filter(None, (e['title'], e['goal'], e['drill'])):
                self.assertRegex(text, '^[A-Z]', e['n'])  # النص إنجليزي مش عربي

    def test_english_lessons_valid(self):
        from core.en_content import SURAH_EN
        ls = tajweed.lessons('en')
        articles = {os.path.basename(f).split('_', 1)[1][:-4]
                    for f in glob.glob(os.path.join(settings.BASE_DIR, 'content_seed', 'articles', '*.txt'))}
        for les in ls:
            self.assertEqual(les['url'], f'/en/tajweed-course/day-{les["n"]}/')
            self.assertNotIn('{{a:', les['body'])
            for ex in les['examples']:
                self.assertTrue(any(marked for _, marked in ex['tokens']), (les['n'], ex['s'], ex['a']))
                self.assertEqual(ex['surah'], SURAH_EN[ex['s'] - 1][0])
            for slug, _ in les['more']:
                self.assertTrue(slug.endswith('-english'), slug)
                self.assertIn(slug, articles, les['n'])
            for q in les['quiz']:
                self.assertTrue(q['id'].startswith('en-'))
                self.assertEqual(len(set(q['options'])), len(q['options']))
        self.assertIn(f'({SURAH_EN[72][0]} 73:4)', ls[0]['body'])
        self.assertEqual(len(tajweed.final_questions('en')), 26)
        spread = Counter(q['answer'] for les in ls for q in les['quiz'])
        self.assertGreater(len(spread), 2)

    def test_english_grade(self):
        pct, review, right, total = tajweed.grade({k[2:]: v for k, v in correct_answers_en().items()}, 'en')
        self.assertEqual((pct, right, total, review), (100, 26, 26, []))
        # إجابات النسخة العربي متتحسبش في الإنجليزي (أرقام الأسئلة مختلفة)
        pct, *_ = tajweed.grade({k[2:]: v for k, v in correct_answers().items()}, 'en')
        self.assertEqual(pct, 0)


class EnglishCoursePagesTests(TestCase):
    def test_landing_indexable_with_hreflang(self):
        r = self.client.get('/en/tajweed-course/')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, '<html lang="en" dir="ltr">')
        self.assertContains(r, 'rel="canonical" href="https://alagme.com/en/tajweed-course/"')
        self.assertContains(r, 'hreflang="ar" href="https://alagme.com/tajweed-course/"')
        self.assertContains(r, '"inLanguage":"en"')
        self.assertContains(r, '/en/tajweed-course/day-1/')
        self.assertContains(r, '/en/tajweed-course/day-30/')
        self.assertContains(r, 'ref=course-landing-en')
        self.assertContains(self.client.get('/tajweed-course/'), 'hreflang="en" href="https://alagme.com/en/tajweed-course/"')

    def test_lessons_render_noindex(self):
        for n in (1, 7, 18, 29, 30):
            r = self.client.get(f'/en/tajweed-course/day-{n}/')
            self.assertEqual(r.status_code, 200, n)
            self.assertContains(r, 'content="noindex, follow"')
            self.assertContains(r, f'ref=course-en-day-{n}')
            self.assertContains(r, f'hreflang="ar" href="https://alagme.com/tajweed-course/day-{n}/"')
        r = self.client.get('/en/tajweed-course/day-1/')
        self.assertContains(r, 'Examples from the Quran')
        self.assertContains(r, 'id="crs-quiz-data"')
        self.assertContains(r, '<mark>')
        self.assertContains(r, 'class="qv"')
        self.assertContains(self.client.get('/en/tajweed-course/day-29/'), 'href="/en/quran/memorization-test/"')
        self.assertContains(self.client.get('/en/tajweed-course/day-30/'), EN_FINAL)
        self.assertContains(self.client.get('/tajweed-course/day-5/'), 'hreflang="en" href="https://alagme.com/en/tajweed-course/day-5/"')
        self.assertEqual(self.client.get('/en/tajweed-course/day-31/').status_code, 404)

    def test_sitemap_has_english_landing_only(self):
        r = self.client.get('/sitemap.xml')
        self.assertContains(r, 'https://alagme.com/en/tajweed-course/</loc>')
        self.assertContains(r, 'https://alagme.com/en/quran/memorization-test/</loc>')
        self.assertNotContains(r, '/en/tajweed-course/day-')

    @mock.patch('accounts.notifications.send_admin_notification')
    def test_english_pass_and_certificate(self, notify):
        r = self.client.post(EN_FINAL, correct_answers_en())
        self.assertContains(r, 'Congratulations')
        self.assertContains(r, 'action="/en/tajweed-course/certificate/"')
        # النجاح في الإنجليزي ميطلعش شهادة عربي
        self.assertRedirects(self.client.post(ISSUE, {'name': 'Maryam Ahmed', 'phone': '+44 7700 900000'}), FINAL)
        r = self.client.post(EN_ISSUE, {'name': 'Maryam Ahmed', 'phone': '+44 7700 900000', 'gender': 'f', 'country': 'UK'})
        cert = CourseCertificate.objects.get()
        self.assertEqual(cert.lang, 'en')
        self.assertRedirects(r, f'/en/tajweed-course/certificate/{cert.code}/')
        self.assertIn('الإنجليزي', notify.call_args[0][0])
        page = self.client.get(cert.get_absolute_url())
        self.assertContains(page, 'Maryam Ahmed')
        self.assertContains(page, 'Certificate of Completion')
        self.assertContains(page, 'noindex')
        self.assertContains(page, 'ref=course-certificate-en')
        # رابط الشهادة على المسار العربي بيحوّل للإنجليزي والعكس
        self.assertRedirects(self.client.get(f'/tajweed-course/certificate/{cert.code}/'), cert.get_absolute_url(),
                             status_code=301)

    def test_english_fail_and_validation(self):
        r = self.client.post(EN_FINAL, correct_answers_en(wrong=10))
        self.assertContains(r, 'You need 70%')
        self.assertContains(r, '/en/tajweed-course/day-')
        self.client.post(EN_FINAL, correct_answers_en(wrong=2))
        r = self.client.post(EN_ISSUE, {'name': 'A', 'phone': '12', 'email': 'x@'})
        self.assertContains(r, 'Enter a valid WhatsApp number')
        self.assertContains(r, 'This email address is not valid')
        self.assertFalse(CourseCertificate.objects.exists())

    def test_english_links(self):
        from blog.cta import tools_for_en
        post = SimpleNamespace(title='Idgham rules', slug='idgham-english')
        self.assertEqual(tools_for_en(post, 'tajweed')[0][0], '/en/tajweed-course/')
        self.assertEqual(tools_for_en(post, 'hifz')[0][0], '/en/quran/memorization-test/')
        for url in ('/en/', '/en/quran/'):
            r = self.client.get(url)
            self.assertContains(r, '/en/tajweed-course/')
            self.assertContains(r, '/en/quran/memorization-test/')
        self.assertContains(self.client.get('/llms.txt'), '/en/tajweed-course/')


class OtherCoursesTests(TestCase):
    """الكورسات التانية (/courses/<slug>/): المحتوى سليم، الصفحات شغالة، والشهادة بتطلع للكورس الصح"""

    def _articles(self):
        return {os.path.basename(f).split('_', 1)[1][:-4]
                for f in glob.glob(os.path.join(settings.BASE_DIR, 'content_seed', 'articles', '*.txt'))}

    def test_content_valid(self):
        from . import engine
        articles = self._articles()
        self.assertEqual(set(engine.CATALOG), {'noor-al-bayan', 'makharij', 'juz-amma', 'waqf-ibtida', 'juz-tabarak', 'juz-qad-sami',
                                               'salah-for-kids', 'seerah-for-kids', 'arkan-for-kids'})
        self.assertEqual(set(engine.CATALOG_EN), {'arabic-alphabet'})
        keys = dict(CourseCertificate.COURSES)
        for c in engine.all_courses() + engine.all_courses('en'):
            self.assertIn(c.meta['key'], keys, c.slug)
            self.assertLessEqual(len(c.meta['meta_description']), 160, c.slug)
            self.assertEqual([l['n'] for l in c.lessons], list(range(1, c.total + 1)), c.slug)
            self.assertEqual(c.lessons[-1]['kind'], 'final', c.slug)
            covered = [n for _, a, b in [(w['title'], w['lessons'][0]['n'], w['lessons'][-1]['n']) for w in c.weeks]
                       for n in range(a, b + 1)]
            self.assertEqual(covered, list(range(1, c.total + 1)), c.slug)
            for les in c.lessons:
                expected = {'lesson': 3, 'review': 5, 'final': 0}[les['kind']]
                self.assertEqual(len(les['quiz']), expected, (c.slug, les['n']))
                self.assertNotIn('{{', les['body'] + ''.join(q['q'] + ''.join(q['options']) for q in les['quiz']))
                for slug, _ in les.get('more', []):
                    self.assertIn(slug, articles, (c.slug, les['n']))
                for q in les['quiz']:
                    self.assertEqual(len(set(q['options'])), len(q['options']), (c.slug, les['n'], q['q']))
            self.assertGreaterEqual(len(c.final_questions()), 10, c.slug)

    def test_pages_render(self):
        from . import engine
        r = self.client.get('/courses/')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        sitemap = self.client.get('/sitemap.xml').content.decode()
        for c in engine.all_courses() + engine.all_courses('en'):
            if c.lang == 'ar':
                self.assertContains(r, c.prefix)
            land = self.client.get(c.prefix)
            self.assertEqual(land.status_code, 200, c.slug)
            self.assertNotIn('X-Robots-Tag', land)
            self.assertContains(land, '"@type":"Course"')
            self.assertContains(land, f'rel="canonical" href="https://alagme.com{c.prefix}"')
            self.assertIn(f'https://alagme.com{c.prefix}</loc>', sitemap)
            for les in c.lessons:
                # دروس ليها seo (أيام حفظ جزء عم) بتتفهرس، والباقي noindex وبرة السايت ماب
                self.assertEqual(f'https://alagme.com{les["url"]}</loc>' in sitemap, bool(les.get('seo')), les['url'])
            for n in (1, c.total):
                les = self.client.get(f'{c.prefix}day-{n}/')
                self.assertEqual(les.status_code, 200, (c.slug, n))
                if c.lesson(n).get('seo'):
                    self.assertContains(les, 'content="index, follow')
                    self.assertContains(les, f'<title>{c.lesson(n)["seo"]["title"]}')
                else:
                    self.assertContains(les, 'content="noindex, follow"')
            self.assertEqual(self.client.get(f'{c.prefix}day-{c.total + 1}/').status_code, 404)
            fin = self.client.get(f'{c.prefix}final-test/')
            self.assertContains(fin, 'type="radio"', count=len(c.final_questions()) * 3)
        self.assertEqual(self.client.get('/courses/nope/').status_code, 404)
        # كل كورس بلغته بس
        self.assertEqual(self.client.get('/courses/arabic-alphabet/').status_code, 404)
        self.assertEqual(self.client.get('/en/courses/juz-amma/').status_code, 404)

    def test_juz_amma_shows_whole_ayat_with_audio(self):
        r = self.client.get('/courses/juz-amma/day-1/')
        self.assertContains(r, 'Husary_128kbps/114001.mp3')
        self.assertContains(r, 'Husary_128kbps/113005.mp3')
        self.assertContains(r, '﴿')  # أسئلة «إيه الآية اللي بعد» بنص المصحف

    @mock.patch('accounts.notifications.send_admin_notification')
    def test_pass_fail_and_certificate(self, notify):
        from . import engine
        c = engine.course('noor-al-bayan')
        qs = c.final_questions()
        right = {'q_' + q['id']: str(c.lessons[q['day'] - 1]['quiz'][engine.FINAL_Q]['answer']) for q in qs}
        wrong = {k: str((int(v) + 1) % 3) for k, v in right.items()}
        r = self.client.post(f'{c.prefix}final-test/', wrong)
        self.assertContains(r, 'محتاج 70%')
        self.assertRedirects(self.client.post(f'{c.prefix}certificate/', {'name': 'أحمد', 'phone': '0100000000'}),
                             f'{c.prefix}final-test/')
        r = self.client.post(f'{c.prefix}final-test/', right)
        self.assertContains(r, 'مبروك')
        r = self.client.post(f'{c.prefix}certificate/', {'name': 'سارة محمد', 'phone': '+20 100 000 0000', 'gender': 'f'})
        cert = CourseCertificate.objects.get()
        self.assertEqual((cert.course, cert.score), ('noor', 100))
        self.assertRedirects(r, cert.get_absolute_url())
        page = self.client.get(cert.get_absolute_url())
        self.assertContains(page, 'سارة محمد')
        self.assertContains(page, c.meta['cert_body'])
        notify.assert_called_once()


class PolishTests(TestCase):
    """روابط الحجز بباقات حقيقية، وروابط الكورسات الجديدة في المقالات، ورحلتي"""

    def test_booking_links_use_real_programs(self):
        from core.site_content import PROGRAMS
        from . import engine
        slugs = {p['slug'] for p in PROGRAMS}
        for c in engine.all_courses() + engine.all_courses('en'):
            self.assertIn(c.meta['booking'], slugs, c.slug)
            for u in (c.prefix, f'{c.prefix}day-1/'):
                self.assertContains(self.client.get(u), f'?program={c.meta["booking"]}&amp;ref=course-{c.slug}')
        self.assertContains(self.client.get('/tajweed-course/'), '?program=ghiras&amp;ref=course-landing')
        # اسم برنامج نص عادي بيتحط في الملاحظات بدل ما يضيع
        r = self.client.get('/contact/?program=' + 'سورة الملك')
        self.assertContains(r, 'مهتم بـسورة الملك')

    def test_article_tools_point_to_new_courses(self):
        from blog.cta import tools_for
        n = SimpleNamespace
        self.assertEqual(tools_for(n(title='علامات الوقف في المصحف', slug='waqf-signs'), 'tajweed')[0][0], '/courses/waqf-ibtida/')
        self.assertEqual(tools_for(n(title='مخارج الحروف', slug='makharij'), 'tajweed')[0][0], '/courses/makharij/')
        self.assertEqual(tools_for(n(title='حفظ جزء عم للأطفال', slug='juz-amma-kids'), 'kids')[0][0], '/courses/juz-amma/')
        kids = [u for u, _ in tools_for(n(title='سورة الملك للأطفال', slug='surat-al-mulk-for-kids'), 'kids')]
        self.assertEqual(kids[0], '/kids/surahs/')
        for key in ('kids', 'hifz', 'tajweed', 'general', 'reading'):
            urls = [u for u, _ in tools_for(n(title='عنوان', slug='x'), key)]
            self.assertEqual(len(urls), len(set(urls)))
            self.assertLessEqual(len(urls), 3)

    def test_journey_lists_courses(self):
        import json
        from . import engine
        r = self.client.get('/journey/')
        self.assertContains(r, 'data-card="courses"')
        cfg = json.loads(r.content.decode().split('id="jr-data" type="application/json">')[1].split('</script>')[0])
        self.assertEqual([c['key'] for c in cfg['courses']], [f'course-{c.slug}-v1' for c in engine.all_courses()])


class NewCoursesTests(TestCase):
    """كورسات حفظ تبارك وقد سمع، كورسات الأطفال، وكورس الحروف بالإنجليزي، وصفحات «طريقة حفظ سورة»"""

    def test_hifz_courses_auto_questions_are_unambiguous(self):
        from learning import quran
        from . import engine
        for slug in ('juz-tabarak', 'juz-qad-sami'):
            c = engine.course(slug)
            self.assertEqual(c.total, 30, slug)
            for les in c.lessons:
                for q in les['quiz']:
                    self.assertNotIn('{{', q['q'])
                    self.assertIn(q['options'][q['answer']], q['options'])
        # كل سورة من تبارك لقد سمع ليها يوم في كورس
        from learning.surah_hifz import course_day
        for n in range(58, 115):
            self.assertIsNotNone(course_day(n), n)

    def test_surah_hifz_pages(self):
        r = self.client.get('/quran/36/hifz/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'يس')
        self.assertContains(r, '"@type":"FAQPage"')
        # سورة من جزء عم بتحول على يومها في الكورس
        r = self.client.get('/quran/112/hifz/')
        self.assertEqual(r.status_code, 301)
        self.assertTrue(r['Location'].startswith('/courses/juz-amma/day-'))
        r = self.client.get('/quran/67/hifz/')
        self.assertTrue(r['Location'].startswith('/courses/juz-tabarak/day-'))
        self.assertEqual(self.client.get('/quran/hifz-surahs/').status_code, 200)
        self.assertEqual(self.client.get('/quran/200/hifz/').status_code, 404)
        sitemap = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('https://alagme.com/quran/36/hifz/</loc>', sitemap)
        self.assertNotIn('https://alagme.com/quran/112/hifz/</loc>', sitemap)

    def test_similar_verses(self):
        from learning.surah_hifz import similar
        # «فبأي ءالاء ربكما تكذبان» متكررة في الرحمن
        hits = similar(55)
        self.assertTrue(hits)
        for h in hits:
            self.assertNotEqual((h['other']['s'], h['other']['a']), (55, h['a']))

    def test_courses_index_groups(self):
        r = self.client.get('/courses/')
        for anchor in ('id="reading"', 'id="hifz"', 'id="kids"'):
            self.assertContains(r, anchor)
        self.assertContains(r, '/courses/salah-for-kids/')

    @mock.patch('accounts.notifications.send_admin_notification')
    def test_english_alphabet_course(self, notify):
        from . import engine
        c = engine.course('arabic-alphabet')
        self.assertEqual((c.lang, c.prefix, c.total), ('en', '/en/courses/arabic-alphabet/', 20))
        land = self.client.get(c.prefix)
        self.assertContains(land, 'lang="en"')
        self.assertContains(land, 'Arabic Alphabet for Quran')
        les = self.client.get(f'{c.prefix}day-1/')
        self.assertContains(les, 'dir="ltr"')
        self.assertContains(les, 'Husary_128kbps/112001.mp3')
        qs = c.final_questions()
        right = {'q_' + q['id']: str(c.lessons[q['day'] - 1]['quiz'][engine.FINAL_Q]['answer']) for q in qs}
        self.client.post(f'{c.prefix}final-test/', right)
        r = self.client.post(f'{c.prefix}certificate/', {'name': 'Sara Ali', 'phone': '+44 7000 000000', 'gender': 'f'})
        cert = CourseCertificate.objects.get()
        self.assertEqual((cert.course, cert.lang, cert.score), ('alphabet', 'en', 100))
        page = self.client.get(r['Location'])
        self.assertContains(page, 'Sara Ali')
        self.assertContains(page, c.meta['cert_body'])
        # روابط: أدوات الإنجليزي وصفحة كورس التجويد
        self.assertContains(self.client.get('/en/tajweed-course/'), '/en/courses/arabic-alphabet/')
        self.assertIn('https://alagme.com/en/courses/arabic-alphabet/</loc>', self.client.get('/sitemap.xml').content.decode())
