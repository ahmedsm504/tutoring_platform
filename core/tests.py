"""اختبارات شاملة: كل صفحة في الموقع بتفتح من غير أخطاء + فحوصات السيو والأمان.

تشغيل:  python manage.py test
"""
import json
import re
import xml.etree.ElementTree as ET
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import URLPattern, URLResolver, get_resolver, reverse
from django.utils import timezone

from accounts.models import Session, StudentProfile
from blog.models import Category, Post
from blog.views import merged_redirects


def live_slug(slug):
    """الـ slug الحالي للمقال (لو اتدمج في صفحة شاملة بيرجع slug الصفحة)"""
    return merged_redirects().get(slug, slug).split('#')[0]
from qna.models import CommunityAnswer, PublicQuestion, QuestionAnswer, QuestionCategory

from .models import Country, Lesson, MonthlyEvaluation, Payment, Student, Supervisor, Teacher

User = get_user_model()
LDJSON_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)

TEST_SETTINGS = dict(SECURE_SSL_REDIRECT=False, ALLOWED_HOSTS=['*'])


def _question_with_answer(text):
    """Use an answer of known length even when all the seed answers have grown."""
    from qna.hubs import hub_questions
    question = hub_questions(QuestionCategory.objects.get(slug='hifz')).first()
    answer = question.official_answer
    answer.answer_text = text
    QuestionAnswer.objects.filter(pk=answer.pk).update(answer_text=text)
    return question


@override_settings(**TEST_SETTINGS)
class SiteSmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.patcher = mock.patch('blog.signals.send_indexnow')
        cls.patcher.start()
        cls.admin = User.objects.create_user('boss', password='pass12345', is_staff=True, is_superuser=True, user_type='admin')
        cls.country = Country.objects.create(name='مصر')
        cls.sup_user = User.objects.create_user('sup', password='pass12345', user_type='supervisor')
        cls.supervisor = Supervisor.objects.create(name='مشرفة', user=cls.sup_user)
        cls.t_user = User.objects.create_user('teach', password='pass12345', user_type='teacher')
        cls.teacher = Teacher.objects.create(name='فاطمة', user=cls.t_user, supervisor=cls.supervisor, phone='01000000000')
        cls.student = Student.objects.create(country=cls.country, teacher=cls.teacher, name='أحمد', month='أكتوبر',
                                             phone='01011111111', guardian_phone='01022222222')
        now = timezone.now()
        cls.lesson = Lesson.objects.create(student=cls.student, teacher=cls.teacher, scheduled_at=now - timezone.timedelta(hours=2))
        Lesson.objects.create(student=cls.student, teacher=cls.teacher, scheduled_at=now + timezone.timedelta(days=1))
        cls.payment = Payment.objects.create(student=cls.student, amount=300)
        cls.evaluation = MonthlyEvaluation.objects.create(student=cls.student, student_name='أحمد', month_label='أكتوبر 2026')
        cls.category = Category.objects.create(name='التجويد', slug='التجويد')
        cls.post = Post.objects.create(title='أحكام النون الساكنة', author=cls.admin, category=cls.category,
                                       content='محتوى ' * 300, status='published', published_at=now,
                                       meta_description='شرح مبسط لأحكام النون الساكنة والتنوين')
        cls.qcat, _ = QuestionCategory.objects.get_or_create(slug='tajweed', defaults={'name': 'التجويد'})
        cls.question = PublicQuestion.objects.create(visitor_name='زائر', title='ما حكم الإدغام؟', question_text='سؤال عن الإدغام بغنة',
                                                     category=cls.qcat, status='approved', slug='idgham')
        QuestionAnswer.objects.create(question=cls.question, answer_text='الإدغام هو...', answered_by=cls.admin)
        CommunityAnswer.objects.create(question=cls.question, answer_text='إجابة من المجتمع', visitor_name='محمد')

    @classmethod
    def tearDownClass(cls):
        cls.patcher.stop()
        super().tearDownClass()

    # ---------------- الصفحات العامة + السيو ----------------
    PUBLIC = ['home', 'about', 'contact', 'pricing', 'quality_standards', 'blog_list', 'qna:question_list', 'qna:ask']

    def _check_seo(self, url, resp):
        html = resp.content.decode()
        self.assertEqual(resp.status_code, 200, url)
        m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
        self.assertTrue(m, f'canonical ناقص في {url}')
        self.assertTrue(m.group(1).startswith('https://alagme.com/'), f'{url}: {m.group(1)}')
        self.assertNotIn('testserver', html, f'{url} فيه دومين الطلب بدل الدومين الأساسي')
        self.assertNotIn('name="googlebot"', html)
        self.assertEqual(html.count('<meta name="description"'), 1, url)
        og = re.search(r'<meta property="og:image" content="([^"]+)"', html)
        self.assertTrue(og and og.group(1).startswith('https://') and og.group(1).count('https://') == 1, f'{url}: og:image غلط')
        blocks = LDJSON_RE.findall(html)
        self.assertTrue(blocks, f'{url}: مفيش structured data')
        for b in blocks:
            try:
                json.loads(b)
            except ValueError as e:
                self.fail(f'{url}: JSON-LD مش سليم: {e}\n{b[:400]}')
        self.assertNotIn('X-Robots-Tag', resp.headers)

    def test_public_pages(self):
        for name in self.PUBLIC:
            url = reverse(name)
            self._check_seo(url, self.client.get(url))

    def test_detail_pages(self):
        for url in [reverse('blog_detail', args=[self.post.slug]), reverse('category_posts', args=[self.category.slug]),
                    reverse('qna:question_detail', args=[self.question.slug])]:
            self._check_seo(url, self.client.get(url))
        html = self.client.get(reverse('blog_detail', args=[self.post.slug])).content.decode()
        self.assertIn('property="og:type" content="article"', html)
        self.assertIn('article:published_time', html)

    def test_contact_form_works(self):
        r = self.client.post(reverse('contact'), {'name': 'ولي أمر', 'country': 'مصر', 'gender': 'male', 'phone': '0100'})
        self.assertRedirects(r, reverse('thank_you'), fetch_redirect_response=False)
        r = self.client.get('/accounts/contact/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], reverse('contact'))

    def test_robots_sitemap_llms_indexnow(self):
        robots = self.client.get('/robots.txt').content.decode()
        self.assertIn('Sitemap: https://alagme.com/sitemap.xml', robots)
        for p in ['/teacher-portal/', '/chat/', '/report/', '/dashboard/']:
            self.assertIn(f'Disallow: {p}', robots)
        r = self.client.get('/sitemap.xml')
        self.assertEqual(r.status_code, 200)
        locs = [e.text for e in ET.fromstring(r.content).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        self.assertTrue(all(l.startswith('https://') for l in locs))
        self.assertFalse(any('/accounts/' in l for l in locs), 'صفحات الدخول/التسجيل لسه في الخريطة')
        self.assertTrue(any('/contact/' in l for l in locs))
        self.assertTrue(any(self.post.slug in l or 'blog/' in l for l in locs))
        self.assertEqual(self.client.get('/llms.txt').status_code, 200)
        from django.conf import settings
        r = self.client.get(f'/{settings.INDEXNOW_KEY}.txt')
        self.assertEqual(r.content.decode(), settings.INDEXNOW_KEY)

    @override_settings(DEBUG=False)
    def test_canonical_host_redirect(self):
        r = self.client.get('/pricing/?x=1', HTTP_HOST='www.alagme.com')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], 'https://alagme.com/pricing/?x=1')
        r = self.client.get('/', HTTP_HOST='tutoringplatform-production-b8c8.up.railway.app')
        self.assertEqual(r.status_code, 301)
        # POST (زي webhook واتساب) مبيتحولش
        r = self.client.post('/chat/whatsapp/webhook/', data='{}', content_type='application/json', HTTP_HOST='www.alagme.com')
        self.assertNotEqual(r.status_code, 301)

    def test_private_pages_noindex(self):
        self.client.force_login(self.admin)
        for url in ['/dashboard/', reverse('student_detail', args=[self.student.id]), reverse('chat_admin_inbox')]:
            self.assertIn('noindex', self.client.get(url).headers.get('X-Robots-Tag', ''), url)
        r = self.client.get(reverse('public_evaluation', args=[self.evaluation.public_token]))
        self.assertEqual(r.status_code, 200)
        self.assertIn('noindex', r.headers.get('X-Robots-Tag', ''))
        self.assertContains(r, reverse('student_login'))

    # ---------------- كل صفحات لوحات التحكم بتفتح ----------------
    def _arg_for(self, name):
        return {
            'country_id': self.country.id, 'student_id': self.student.id, 'teacher_id': self.teacher.id,
            'year': timezone.now().year, 'month': timezone.now().month, 'payment_id': self.payment.id,
            'lesson_id': self.lesson.id, 'evaluation_id': self.evaluation.id, 'supervisor_id': self.supervisor.id,
            'doc_id': 999999, 'record_id': 999999, 'expense_id': 999999, 'request_id': 999999,
            'token': self.evaluation.public_token, 'message_id': 999999, 'conv_id': 999999,
        }.get(name)

    def _walk(self, patterns, prefix=''):
        for p in patterns:
            if isinstance(p, URLResolver):
                yield from self._walk(p.url_patterns, prefix + str(p.pattern))
            elif isinstance(p, URLPattern) and p.name:
                yield p, prefix + str(p.pattern)

    def _get_all(self, user, path_filter):
        self.client.force_login(user)
        errors = []
        for p, route in self._walk(get_resolver().url_patterns):
            if not path_filter(route):
                continue
            kwargs = {}
            ok = True
            for k in re.findall(r'<(?:\w+:)?(\w+)>', route):
                v = self._arg_for(k)
                if v is None:
                    ok = False
                kwargs[k] = v
            if not ok:
                continue
            try:
                url = reverse(p.name, kwargs=kwargs) if ':' not in route else None
            except Exception:
                continue
            if not url:
                continue
            resp = self.client.get(url)
            if resp.status_code >= 500:
                errors.append(f'{url} -> {resp.status_code}')
        self.assertEqual(errors, [])

    def test_admin_pages_no_500(self):
        self._get_all(self.admin, lambda r: not r.startswith(('admin/', 'teacher-portal', 'supervisor-portal', 'student-portal')))

    def test_teacher_portal_no_500_and_no_phones(self):
        self._get_all(self.t_user, lambda r: r.startswith('teacher-portal') and 'logout' not in r)
        self.client.force_login(self.t_user)
        for url in [reverse('teacher_portal_home'), reverse('teacher_lessons_table'), reverse('teacher_add_lessons'), reverse('chat_teacher_inbox')]:
            html = self.client.get(url).content.decode()
            self.assertNotIn('01011111111', html)
            self.assertNotIn('01022222222', html)

    def test_supervisor_portal_no_500(self):
        self._get_all(self.sup_user, lambda r: r.startswith('supervisor-portal') and 'logout' not in r)

    # ---------------- أمان ----------------
    def test_toggle_status_requires_post(self):
        self.client.force_login(self.admin)
        self.client.get(reverse('toggle_student_status', args=[self.student.id]))
        self.student.refresh_from_db()
        self.assertEqual(self.student.status, 'active')
        self.client.post(reverse('toggle_student_status', args=[self.student.id]))
        self.student.refresh_from_db()
        self.assertEqual(self.student.status, 'inactive')

    def test_mark_lesson_no_open_redirect(self):
        self.client.force_login(self.admin)
        r = self.client.post(reverse('mark_lesson', args=[self.lesson.id]), {'status': 'completed', 'next': 'https://evil.example/'})
        self.assertNotIn('evil.example', r['Location'])

    def test_teacher_login_account_type(self):
        self.client.force_login(self.admin)
        t = Teacher.objects.create(name='جديدة')
        self.client.post(reverse('create_teacher_login', args=[t.id]), {'username': 'newt', 'password': 'abc12345', 'password2': 'abc12345'})
        u = User.objects.get(username='newt')
        self.assertEqual(u.user_type, 'teacher')
        self.assertFalse(StudentProfile.objects.filter(user=u).exists())
        self.client.logout()
        r = self.client.post(reverse('login'), {'username': 'newt', 'password': 'abc12345'})
        self.assertEqual(r['Location'], reverse('teacher_portal_home'))

    def test_legacy_supervisor_dashboard_idor(self):
        other_sup = User.objects.create_user('legacy_sup', password='x12345678', user_type='supervisor')
        stu_user = User.objects.create_user('stu', password='x12345678', user_type='student')
        profile = StudentProfile.objects.get(user=stu_user)
        sess = Session.objects.create(student=profile, date=timezone.now())
        self.client.force_login(other_sup)  # مش المشرف بتاع الطالب ده
        self.client.post(reverse('supervisor_dashboard'), {'delete_session': '1', 'session_id': sess.id})
        self.assertTrue(Session.objects.filter(pk=sess.pk).exists())


@override_settings(SECURE_SSL_REDIRECT=False)
class HardeningTests(TestCase):
    def test_scanner_paths_get_tiny_404(self):
        for p in ['/.env', '/.git/config', '/wp-content/debug.log', '/api/phpinfo.php', '/auth.json', '/config.json']:
            r = self.client.get(p)
            self.assertEqual(r.status_code, 404, p)
            self.assertEqual(r.content, b'Not Found')

    def test_real_pages_not_blocked(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/quran/18/').status_code, 200)

    def test_ads_txt(self):
        r = self.client.get('/ads.txt')
        self.assertContains(r, 'pub-4253419170065458, DIRECT')


@override_settings(SECURE_SSL_REDIRECT=False)
class SeededContentTests(TestCase):
    """المقالات والأسئلة الجاهزة بتتضاف مع migrate وبتظهر صح"""

    def test_articles_seeded_and_render(self):
        from blog.models import Post
        from content_seed import load_articles
        slugs = [a['slug'] for a in load_articles()]
        self.assertEqual(Post.objects.filter(slug__in=slugs, status='published').count(), len(slugs))
        r = self.client.get('/blog/noon-sakinah-tanween-rules/', follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, '<h2 id=')
        self.assertContains(r, 'class="toc-box"')
        self.assertContains(r, '<table>')
        self.assertContains(r, 'class="qv"')
        self.assertContains(r, '/static/images/blog/noon-sakinah-tanween-rules.jpg')
        self.assertNotIn('**', r.content.decode())

    def test_article_internal_links_resolve(self):
        import re
        from content_seed import load_articles
        from content_seed.questions import QUESTIONS
        bodies = [a['body'] for a in load_articles()] + [q[3] for q in QUESTIONS]
        links = set()
        for b in bodies:
            links |= set(re.findall(r'\]\((/[^)#\s]*)', b))
        for url in sorted(links):
            if url.startswith('/student-portal/'):
                continue
            self.assertIn(self.client.get(url).status_code, (200,), url)

    def test_questions_seeded(self):
        from qna.models import PublicQuestion
        from content_seed.questions import QUESTIONS
        self.assertGreaterEqual(PublicQuestion.objects.filter(status='approved', official_answer__isnull=False).count(), len(QUESTIONS))
        q = PublicQuestion.objects.get(title='كم عدد سور وآيات وأجزاء القرآن الكريم؟')
        r = self.client.get(q.get_absolute_url())
        self.assertContains(r, '6236')
        self.assertContains(r, 'QAPage')

    def test_policy_pages(self):
        for url in ['/privacy-policy/', '/terms/', '/editorial-policy/']:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(self.client.get('/privacy-policy/'), 'adssettings.google.com')
        self.assertContains(self.client.get('/sitemap.xml'), '/privacy-policy/')

    def test_public_content_and_booking_ads(self):
        for url in ['/contact/', '/accounts/login/', '/en/contact/', '/fr/contact/']:
            self.assertNotContains(self.client.get(url, follow=True), 'adsbygoogle.js', msg_prefix=url)
        # Short published articles also carry the requested in-article unit.
        short = min(Post.objects.indexable(), key=lambda p: len(p.content))
        page = self.client.get(f'/blog/{short.slug}/', follow=True)
        self.assertContains(page, 'adsbygoogle.js', count=1)
        self.assertContains(page, 'data-ad-slot="2968451133"')
        rich = next(p for p in Post.objects.indexable() if p.shows_ads)
        r = self.client.get(f'/blog/{rich.slug}/', follow=True)
        self.assertContains(r, 'adsbygoogle.js')
        self.assertNotContains(r, 'noindex')
        self.assertContains(self.client.get('/'), 'adsbygoogle.js')
        # صفحة الأسئلة العامة بتتفهرس؛ السؤال الفردي (إجابة قصيرة) noindex وبيتفهرس جوه صفحة التجميع بتاعة تصنيفه
        self.assertNotContains(self.client.get(reverse('qna:question_list')), 'noindex')
        from qna.hubs import question_hub_url
        answered = _question_with_answer('راجع ما حفظته كل يوم.')
        detail = self.client.get(reverse('qna:question_detail', args=[answered.slug]))
        self.assertContains(detail, 'noindex, follow')
        hub = question_hub_url(answered)
        self.assertContains(detail, hub)
        hub_page = self.client.get(hub.split('#')[0])
        self.assertNotContains(hub_page, 'noindex')
        self.assertContains(hub_page, f'id="q-{answered.id}"')
        self.assertContains(hub_page, 'adsbygoogle.js')
        self.assertContains(self.client.get(reverse('qna:question_list') + '?category=hifz'), 'noindex, follow')
        self.assertContains(self.client.get(reverse('qna:question_list') + '?search=x'), 'noindex, follow')


@override_settings(SECURE_SSL_REDIRECT=False)
class Wave2Tests(TestCase):
    def test_english_article_lang_and_hreflang(self):
        r = self.client.get('/blog/noon-sakinah-tanween-rules-english/', follow=True)
        self.assertContains(r, '<html lang="en"')
        self.assertContains(r, 'hreflang="ar" href="https://alagme.com/blog/noon-sakinah-tanween-rules/"')
        self.assertContains(r, 'lang="en" dir="ltr"')
        self.assertContains(r, 'In this article')
        r = self.client.get('/blog/noon-sakinah-tanween-rules/', follow=True)
        self.assertContains(r, '<html lang="ar"')
        self.assertContains(r, 'hreflang="en" href="https://alagme.com/blog/noon-sakinah-tanween-rules-english/"')

    def test_english_question_page(self):
        from qna.models import PublicQuestion
        q = PublicQuestion.objects.get(title='How many counts is Madd Lazim?')
        r = self.client.get(q.get_absolute_url())
        self.assertContains(r, '<html lang="en"')
        self.assertContains(r, 'Our answer')

    def test_feeds(self):
        r = self.client.get('/blog/feed/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, '<rss')
        newest = Post.objects.filter(status='published').order_by('-published_at').first()
        self.assertContains(r, f'/blog/{newest.slug}/')
        r = self.client.get('/questions/feed/')
        self.assertContains(r, '<rss')

    def test_indexnow_command_tracks_pings(self):
        from io import StringIO
        from unittest import mock
        from django.core.management import call_command
        from core.models import IndexNowPing
        with mock.patch('core.indexnow.send_indexnow_batch', return_value=True) as send:
            call_command('indexnow_ping', '--force', stdout=StringIO())
            urls = send.call_args[0][0]
            self.assertIn('https://alagme.com/blog/madd-types-tajweed/', urls)
            self.assertIn('https://alagme.com/quran/18/', urls)
            n = IndexNowPing.objects.count()
            self.assertEqual(n, len(urls))
            call_command('indexnow_ping', '--force', stdout=StringIO())
            self.assertEqual(send.call_count, 1)  # المرة التانية مفيش جديد


@override_settings(**TEST_SETTINGS)
class Wave3Tests(TestCase):
    def test_blog_and_questions_counters(self):
        r = self.client.get('/blog/')
        self.assertContains(r, 'class="stats-band"')
        self.assertContains(r, 'مقال منشور')
        self.assertContains(r, 'قراءة')
        self.assertIn('total_views', r.context)
        r = self.client.get(reverse('qna:question_list'))
        self.assertContains(r, 'class="stats-band"')
        self.assertContains(r, 'سؤال مُجاب')
        self.assertContains(r, 'مشاهدة')
        self.assertIn('total_views', r.context)

    def test_wave3_content_seeded(self):
        self.assertTrue(Post.objects.filter(slug=live_slug('quran-revision-games-kids-english'), status='published').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='What is Iqlab in Tajweed?').exists())
        r = self.client.get('/blog/ayat-al-kursi-tajweed-english/', follow=True)
        self.assertContains(r, '<html lang="en"')
        self.assertEqual(r.status_code, 200)

    def test_every_admin_page_opens(self):
        """كل صفحات الأدمن (القائمة + الإضافة + التعديل) تفتح من غير 500."""
        from django.contrib import admin
        from blog.models import Comment
        admin_user = User.objects.create_superuser('wave3admin', 'a3@example.com', 'x-Pass-12345')
        post = Post.objects.filter(status='published').first()
        Comment.objects.create(post=post, author_name='t', author_email='t@example.com', content='hi', is_approved=False)
        Post.objects.filter(pk=post.pk).update(is_featured=True)
        self.client.force_login(admin_user)
        from django.test import RequestFactory
        req = RequestFactory().get('/admin/')
        req.user = admin_user
        for model, model_admin in admin.site._registry.items():
            opts = model._meta
            names = ('changelist', 'add') if model_admin.has_add_permission(req) else ('changelist',)
            for name in names:
                url = reverse(f'admin:{opts.app_label}_{opts.model_name}_{name}')
                self.assertEqual(self.client.get(url).status_code, 200, url)
            obj = model.objects.first()
            if obj is not None:
                url = reverse(f'admin:{opts.app_label}_{opts.model_name}_change', args=[obj.pk])
                self.assertEqual(self.client.get(url).status_code, 200, url)
        r = self.client.post(reverse('admin:blog_category_add'), {'name': 'تصنيف تجربة', 'slug': 'test-cat', 'description': 'x', 'icon': '📁'})
        self.assertEqual(r.status_code, 302)

    def test_seo_title_and_card_thumbs(self):
        from core.templatetags.content_tags import card_img, seo_title
        self.assertEqual(seo_title('قصير', 'مدونة العجمي'), 'قصير | مدونة العجمي')
        long_title = 'x' * 55
        self.assertEqual(seo_title(long_title, 'مدونة العجمي'), long_title)
        self.assertEqual(card_img('https://alagme.com/static/images/blog/madd-types-tajweed.jpg'),
                         'https://alagme.com/static/images/blog/thumbs/madd-types-tajweed.webp')
        self.assertEqual(card_img('https://res.cloudinary.com/x/y.jpg'), 'https://res.cloudinary.com/x/y.jpg')
        r = self.client.get('/blog/')
        self.assertContains(r, '/static/images/blog/thumbs/')
        self.assertNotContains(r, '"@type": "FAQPage"')
        r = self.client.get('/blog/madd-types-tajweed/', follow=True)
        self.assertContains(r, 'class="stat-num"', count=0)
        self.assertContains(r, 'og:image:alt" content="أنواع المد')

    def test_site_domain_is_production(self):
        from django.contrib.sites.models import Site
        self.assertEqual(Site.objects.get(pk=1).domain, 'alagme.com')


@override_settings(**TEST_SETTINGS)
class Wave4Tests(TestCase):
    def test_wave4_content_seeded_and_ordered(self):
        from content_seed import load_articles
        arts = load_articles()
        self.assertTrue(Post.objects.filter(slug=live_slug('juz-amma-plan-for-kids'), status='published').exists())
        # آخر مقال = صاحب أكبر رقم (ترتيب رقمي مش أبجدي)
        from content_seed import ARTICLES_DIR
        last = max(ARTICLES_DIR.glob('*.txt'), key=lambda f: int(f.stem.split('_', 1)[0]))
        self.assertEqual(arts[-1]['slug'], last.stem.split('_', 1)[1])
        for slug in ('mutashabihat-juz-amma', 'sujud-al-tilawa-places', 'quran-corner-at-home'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='هل «الصراط» تُقرأ بالصاد أم بالسين؟').exists())


@override_settings(**TEST_SETTINGS)
class NotificationTests(TestCase):
    """الإشعار يتبعت مرة واحدة بالظبط، في الوقت الصح."""

    def setUp(self):
        self.author = User.objects.create_user('notif_author', 'na@example.com', 'x-Pass-12345')

    def _post(self, **kw):
        d = dict(title='مقال إشعارات', slug=f'notif-{Post.objects.count()}', author=self.author,
                 content='نص', excerpt='ملخص', status='draft')
        d.update(kw)
        return Post.objects.create(**d)

    def test_post_notified_once_on_publish(self):
        with mock.patch('blog.signals.send_in_background') as bg:
            p = self._post(status='draft')
            self.assertEqual(bg.call_count, 0)
            p.status = 'published'
            p.published_at = timezone.now()
            p.save()
            self.assertEqual(bg.call_count, 1)
            self.assertIn('/blog/', bg.call_args.kwargs['url'])
            p.title = 'تعديل'
            p.save()
            self.assertEqual(bg.call_count, 1)  # التعديل مبيبعتش تاني
        p.refresh_from_db()
        self.assertIsNotNone(p.push_sent_at)

    def test_post_created_published_notifies(self):
        with mock.patch('blog.signals.send_in_background') as bg:
            self._post(status='published', published_at=timezone.now())
            self.assertEqual(bg.call_count, 1)

    def test_question_flow(self):
        with mock.patch('qna.signals.send_in_background') as bg:
            q = PublicQuestion.objects.create(title='سؤال إشعار جديد', question_text='نص السؤال هنا', visitor_name='زائر', status='pending')
            funcs = [c.args[0].__name__ for c in bg.call_args_list]
            self.assertIn('send_admin_notification', funcs)
            bg.reset_mock()
            q.status = 'approved'
            q.save()
            self.assertEqual([c.args[0].__name__ for c in bg.call_args_list], ['send_public_notification'])
            self.assertEqual(bg.call_args.kwargs['title'], '❓ سؤال جديد')
            q.save()
            self.assertEqual(bg.call_count, 1)
            # إجابة بعد فترة → «تمت الإجابة»
            PublicQuestion.objects.filter(pk=q.pk).update(push_sent_at=timezone.now() - timezone.timedelta(hours=1))
            bg.reset_mock()
            QuestionAnswer.objects.create(question=q, answer_text='الإجابة')
            titles = [c.kwargs.get('title') for c in bg.call_args_list]
            self.assertIn('✅ تمت الإجابة', titles)

    def test_digest_sends_single_notification(self):
        from io import StringIO
        from django.core.management import call_command
        Post.objects.update(push_sent_at=timezone.now())
        PublicQuestion.objects.update(push_sent_at=timezone.now())
        for i in range(3):
            Post.objects.filter(pk=self._post(status='draft').pk).update(status='published', published_at=timezone.now())
        with mock.patch('accounts.notifications.is_configured', return_value=True), \
             mock.patch('accounts.notifications.send_public_notification') as send:
            call_command('send_content_digest', stdout=StringIO())
            self.assertEqual(send.call_count, 1)
            self.assertIn('3 مقال', send.call_args.kwargs['message'])
            call_command('send_content_digest', stdout=StringIO())
            self.assertEqual(send.call_count, 1)  # مبيتكررش

    def test_push_card_on_article(self):
        r = self.client.get('/blog/madd-types-tajweed/', follow=True)
        self.assertContains(r, 'data-push-card')


@override_settings(**TEST_SETTINGS)
class NotificationTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser('pushadmin', 'p@example.com', 'x-Pass-12345')

    def test_push_status_page(self):
        self.assertEqual(self.client.get('/admin/push-status/').status_code, 302)  # لازم دخول
        self.client.force_login(self.admin)
        r = self.client.get('/admin/push-status/')
        self.assertContains(r, 'حالة الإشعارات')
        self.assertContains(r, 'FIREBASE_CREDENTIALS_JSON')  # مش متظبط في الاختبارات

    def test_push_diagnostics(self):
        from types import SimpleNamespace
        from accounts.models import FCMToken
        from core.models import PushLog
        self.client.force_login(self.admin)
        # خطأ من المتصفح بيتسجل
        r = self.client.post('/save-fcm-token/', data=json.dumps({'client_error': 'messaging/token-subscribe-failed: x', 'page': '/'}),
                             content_type='application/json')
        self.assertEqual(r.json()['status'], 'logged')
        self.assertTrue(PushLog.objects.filter(kind='client', error__contains='token-subscribe-failed').exists())
        # اختبار توكن بعينه بيرجع نتيجة Firebase الحرفية
        ok = SimpleNamespace(responses=[SimpleNamespace(success=True, message_id='projects/x/messages/123', exception=None)])
        with mock.patch('accounts.notifications.is_configured', return_value=True), \
                mock.patch('accounts.notifications._send', return_value=[(['t'], ok)]):
            r = self.client.post('/admin/push-status/', {'target': 'token', 'token': 'abc'})
        self.assertEqual(r.json(), {'ok': True, 'message_id': 'projects/x/messages/123'})
        # أزرار الإرسال بترجع JSON لما تتنادى من الصفحة
        r = self.client.post('/admin/push-status/', {'target': 'me'}, HTTP_X_REQUESTED_WITH='fetch')
        self.assertFalse(r.json()['ok'])  # Firebase مش متظبط في الاختبارات

    def test_config_errors_do_not_delete_subscribers(self):
        from types import SimpleNamespace
        from accounts.models import FCMToken
        from accounts.notifications import _cleanup
        FCMToken.objects.create(token='keep-me')
        FCMToken.objects.create(token='dead-one')
        class SenderIdMismatchError(Exception):
            pass
        class UnregisteredError(Exception):
            pass
        resp = SimpleNamespace(responses=[SimpleNamespace(success=False, exception=SenderIdMismatchError('x')),
                                          SimpleNamespace(success=False, exception=UnregisteredError('y'))])
        _cleanup([(['keep-me', 'dead-one'], resp)])
        self.assertTrue(FCMToken.objects.filter(token='keep-me').exists())
        self.assertFalse(FCMToken.objects.filter(token='dead-one').exists())

    def test_digest_keeps_content_pending_without_firebase(self):
        from io import StringIO
        from django.core.management import call_command
        Post.objects.update(push_sent_at=None, published_at=timezone.now())
        with mock.patch('accounts.notifications.is_configured', return_value=False):
            call_command('send_content_digest', stdout=StringIO())
        self.assertFalse(Post.objects.filter(status='published', push_sent_at__isnull=False).exists())

    def test_question_push_waits_for_answer(self):
        cat = QuestionCategory.objects.first()
        with mock.patch('qna.signals.notify_question', return_value=True) as notify, \
                mock.patch('qna.signals.send_indexnow'), mock.patch('qna.signals.send_in_background'), \
                self.captureOnCommitCallbacks(execute=True):
            q = PublicQuestion.objects.create(title='سؤال اختبار الإشعار بدون إجابة', question_text='نص السؤال للاختبار هنا',
                                              visitor_name='زائر', category=cat, status='approved')
            self.assertFalse(notify.called)
            QuestionAnswer.objects.create(question=q, answer_text='إجابة رسمية طويلة بما يكفي للاختبار', answered_by=self.admin)
            self.assertTrue(notify.called)

    def test_new_post_triggers_push(self):
        with mock.patch('blog.signals.send_in_background') as bg, \
                mock.patch('blog.signals.send_indexnow'):
            p = Post.objects.create(title='مقال اختبار الإشعار', slug='push-test-post', author=self.admin,
                                    content='محتوى', status='published', published_at=timezone.now())
        self.assertTrue(bg.called)
        p.refresh_from_db()
        self.assertIsNotNone(p.push_sent_at)


@override_settings(**TEST_SETTINGS)
class Wave5Tests(TestCase):
    def test_wave5_content(self):
        for slug in ('ibtida-where-to-restart', 'father-role-in-quran', 'family-quran-quiz-for-kids'):
            self.assertEqual(self.client.get(f'/blog/{slug}/', follow=True).status_code, 200, slug)
        self.assertTrue(PublicQuestion.objects.filter(title='ما الفرق بين التأسيس والتحفيظ؟').exists())

    def test_firebase_key_parsing_is_tolerant(self):
        import base64
        from accounts.notifications import _parse_key
        d = {'type': 'service_account', 'project_id': 'alagme-notifications',
             'private_key': '-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY-----\n', 'client_email': 'a@b'}
        raw = json.dumps(d)
        for v in (raw, f"'{raw}'", base64.b64encode(raw.encode()).decode(), json.dumps(raw), raw.replace('\\n', '\\\\n')):
            self.assertEqual(_parse_key(v)['private_key'].count('\n'), 3)
        with self.assertRaises(ValueError):
            _parse_key('{"type": "x"}')


@override_settings(**TEST_SETTINGS)
class Wave6Tests(TestCase):
    def test_wave6_content(self):
        for slug in ('tahzib-al-quran-fami-bishawq', 'prophets-in-quran-for-kids', 'divine-names-at-verse-endings'):
            self.assertEqual(self.client.get(f'/blog/{slug}/', follow=True).status_code, 200, slug)
        self.assertTrue(PublicQuestion.objects.filter(title='ما أرجى آية في القرآن؟').exists())


@override_settings(**TEST_SETTINGS)
class Wave7Tests(TestCase):
    def test_wave7_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 200)
        for slug in ('hajr-al-quran-five-types', 'madinah-mushaf-story', 'yusuf-story-for-kids', 'tajweed-applied-surat-al-mulk'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='كيف أرتب الحواميم السبع في ذهني؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='ما هي «المسبّحات»؟').exists())


@override_settings(**TEST_SETTINGS)
class Wave8Tests(TestCase):
    def test_wave8_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 300)
        for slug in ('memorize-surat-al-imran', 'tajweed-applied-surat-an-naba', 'sulayman-story-for-kids', 'parables-in-the-quran'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='كيف أقرأ «ءأعجمي» في سورة فصلت؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='ما هو «المصحف الإمام»؟').exists())


@override_settings(**TEST_SETTINGS)
class Wave9Tests(TestCase):
    def test_wave9_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 450)
        for slug in ('juz-1-memorization-plan', 'four-sakt-positions-hafs', 'asiya-story-for-kids',
                     'tafsir-surat-al-ikhlas', 'angels-in-the-quran', 'quran-at-work'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='ما الفرق بين اللام الشمسية واللام القمرية؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='هل الجن يستمعون إلى القرآن؟').exists())


class PushMessageBuildTests(TestCase):
    def test_build_message_uses_valid_webpush_kwargs(self):
        from accounts.notifications import _build_message
        msg = _build_message(['tok'], 'عنوان', 'نص', 'https://alagme.com/')
        self.assertEqual(msg.webpush.notification.direction, 'rtl')
        self.assertEqual(msg.webpush.notification.language, 'ar')


class Wave10Tests(TestCase):
    def test_wave10_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 600)
        for slug in ('juz-6-memorization-plan', 'tafsir-surat-al-mulk', 'ghulam-and-king-story-for-kids',
                     'ibad-al-rahman-traits', 'nasikh-mansukh', 'quran-companion-for-the-sick'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='ما الفرق بين الخوف والخشية في القرآن؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='هل يحتاج معلم القرآن أونلاين إلى إجازة؟').exists())

    def test_juz21_refresh(self):
        from blog.models import Post
        p = Post.objects.get(slug=live_slug('history-of-juz-and-hizb-divisions'))
        self.assertIn('العنكبوت: 46', p.content)


class SiteIndexAndCachingTests(TestCase):
    def test_site_index_lists_content(self):
        r = self.client.get('/site-index/')
        self.assertEqual(r.status_code, 200)
        rich = Post.objects.indexable().first()
        self.assertContains(r, f'/blog/{rich.slug}/')
        # المقالات المدموجة (redirect) مش في الفهرس، والأسئلة المجابة فيه
        for old in list(merged_redirects())[:50]:
            self.assertNotContains(r, f'/blog/{old}/"')
        self.assertContains(r, '/questions/topic/')
        self.assertNotContains(r, '/questions/question/')
        self.assertNotIn('X-Robots-Tag', r.headers)

    def test_sitemap_has_site_index(self):
        r = self.client.get('/sitemap.xml')
        self.assertEqual(r.status_code, 200)

    def test_blog_detail_conditional_get(self):
        url = f"/blog/{live_slug('nasikh-mansukh')}/"
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertIn('Last-Modified', r)
        r2 = self.client.get(url, HTTP_IF_MODIFIED_SINCE=r['Last-Modified'])
        self.assertEqual(r2.status_code, 304)


class Wave11Tests(TestCase):
    def test_wave11_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 750)
        for slug in ('tafsir-surat-al-hujurat', 'tajweed-applied-surat-qaf', 'kids-birr-parents-from-quran',
                     'amanah-in-the-quran', 'zayd-ibn-thabit-and-the-quran', 'tafsir-ibn-ashur-introduction'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='هل يجوز الوقف على «كلا» في كل مواضعها في القرآن؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='ما حكم الحلف على المصحف؟').exists())


class Wave12Tests(TestCase):
    def test_wave12_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 950)
        for slug in ('tafsir-surat-al-baqarah', 'allah-name-as-samad-meaning', 'tafsir-ayah-dua-dhi-an-nun',
                     'hudhud-story-for-kids', 'mutashabihat-surat-ash-shuara', 'why-quran-in-arabic',
                     'idgham-mithlayn', 'how-to-test-your-tajweed-level'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='ما معنى اسم الله الصمد؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='هل في «اركب معنا» بسورة هود إدغام؟').exists())


class Wave13Tests(TestCase):
    def test_wave13_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 1150)
        for slug in ('allah-name-al-jabbar-meaning', 'tafsir-ayah-rabbana-la-tuzigh-qulubana',
                     'maida-table-story-for-kids', 'mutashabihat-surat-al-kahf', 'ibrahim-in-the-quran',
                     'madd-farq-and-tamkin', 'tafsir-al-baghawi-introduction', 'quran-translations-history'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='ما معنى اسم الله الجبار؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='كيف أقرأ «اتقوا والذين» وهل فيها مد؟').exists())


class Wave14Tests(TestCase):
    def test_wave14_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 1350)
        for slug in ('allah-names-al-awwal-al-akhir-meaning', 'tajweed-applied-zumar-53-55',
                     'mutashabihat-surat-taha', 'hifz-for-shift-workers', 'surat-al-falaq-for-kids',
                     'surat-at-tariq-for-kids'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='كيف أقرأ «لكنا هو الله ربي» في سورة الكهف؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='ما معنى هجر القرآن؟').exists())

    def test_wave14_fits_postgres_limits(self):
        from content_seed import load_articles
        from blog.models import Post
        slug_max = Post._meta.get_field('slug').max_length
        for a in load_articles():
            self.assertLessEqual(len(a['slug']), slug_max, a['slug'])
        from content_seed.questions_wave14 import QUESTIONS_AR14
        tmax = PublicQuestion._meta.get_field('title').max_length
        for q in QUESTIONS_AR14:
            self.assertLessEqual(len(q[1]), tmax, q[1])


class Wave15Tests(TestCase):
    def test_wave15_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 1476)
        for slug in ('surat-an-naba-for-kids', 'rain-in-the-quran', 'allah-name-al-ghaffar-meaning',
                     'mutashabihat-surat-sad', 'tafsir-ayah-nahnu-aqrabu-ilayhi', 'markets-in-the-quran'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')
        self.assertTrue(PublicQuestion.objects.filter(title='من هم القراء العشرة ورواتهم؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='كيف أقرأ «نُجي المؤمنين» في سورة الأنبياء؟').exists())

    def test_article_slugs_unique(self):
        from content_seed import load_articles
        slugs = [a['slug'] for a in load_articles()]
        dups = sorted({s for s in slugs if slugs.count(s) > 1})
        self.assertEqual(dups, [])

    def test_wave15_fits_postgres_limits(self):
        from content_seed.questions_wave15 import QUESTIONS_AR15
        tmax = PublicQuestion._meta.get_field('title').max_length
        for q in QUESTIONS_AR15:
            self.assertLessEqual(len(q[1]), tmax, q[1])


class Wave16Tests(TestCase):
    def test_wave16_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 1548)
        for slug in ('surat-nuh-for-kids', 'abu-amr-ad-dani-biography', 'allah-name-al-mannan-meaning',
                     'mutashabihat-surat-al-qamar', 'tafsir-ayah-fafirru-ila-allah', 'ya-bani-adam-calls'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, '<html lang="ar"')


class Wave17Tests(TestCase):
    def test_wave17_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 1606)
        for slug in ('tafsir-ayah-wa-ma-min-dabbatin', 'aisha-and-the-quran', 'surat-al-mulk-for-kids',
                     'mubhamat-al-quran', 'meem-sakinah-rules-english', 'surah-yasin-meaning-english'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)

    def test_english_wave17_has_arabic_counterpart(self):
        r = self.client.get('/blog/qalqalah-rules-english/', follow=True)
        self.assertContains(r, '/blog/qalqalah-rules/')


class Wave18Tests(TestCase):
    def test_wave18_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 1650)
        for slug in ('surah-ar-rahman-meaning-english', 'compilation-of-the-quran-english',
                     'tafsir-ayah-fasbir-sabran-jamila', 'tajweed-applied-imran-159',
                     'kids-family-ties-from-quran', 'yusuf-shirt-three-times'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)

    def test_english_wave18_hreflang(self):
        # المقالين اتدمجوا في صفحات شاملة (إنجليزي وعربي) فالرابط القديم بيوصل للصفحة الإنجليزية
        r = self.client.get('/blog/surah-al-qadr-meaning-english/', follow=True)
        self.assertContains(r, '<html lang="en"')
        r = self.client.get('/blog/juz-1-of-the-quran-summary-english/')
        self.assertContains(r, 'hreflang="ar"')
        self.assertContains(r, '/blog/juz-1-themes-and-summary/')


class Wave19Tests(TestCase):
    def test_wave19_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 1748)
        for slug in ('surah-an-naba-meaning-english', 'surah-ar-rum-meaning-english',
                     'tafsir-ayah-inni-jailun-fil-ard-khalifa', 'tajweed-applied-ibrahim-7',
                     'tafsir-ayah-yamhu-allahu-ma-yasha'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
        self.assertTrue(PublicQuestion.objects.filter(title='ما معنى «أهل القرآن» في الحديث؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='What does Bismillah ar-Rahman ar-Rahim mean?').exists())

    def test_wave19_fits_postgres_limits(self):
        from content_seed.questions_wave19 import QUESTIONS_AR19
        tmax = PublicQuestion._meta.get_field('title').max_length
        titles = [q[1] for q in QUESTIONS_AR19]
        self.assertEqual(len(titles), len(set(titles)))
        for t in titles:
            self.assertLessEqual(len(t), tmax, t)


class Wave20Tests(TestCase):
    def test_wave20_content(self):
        from content_seed import load_articles
        self.assertGreaterEqual((len(load_articles()) + len(merged_redirects())), 1846)
        for slug in ('surah-al-baqarah-meaning-english', 'surah-maryam-meaning-english',
                     'wa-idha-saalaka-ibadi-meaning-english', 'tafsir-ayah-fasfah-as-safh-al-jamil',
                     'surah-al-fatiha-meaning-english'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
        self.assertTrue(PublicQuestion.objects.filter(title='لماذا سُمي القرآن «الفرقان»؟').exists())
        self.assertTrue(PublicQuestion.objects.filter(title='Is it permissible to kiss the Mushaf?').exists())

    def test_wave20_english_hreflang_pairs(self):
        from content_seed import load_articles
        arts = {a['slug']: a for a in load_articles()}
        # كل ترجمة لسه مربوطة بمقال عربي موجود (بعد دمج المقالات القصيرة)
        for a in arts.values():
            if a.get('translation_of'):
                self.assertIn(a['translation_of'], arts, a['slug'])

    def test_wave20_fits_postgres_limits(self):
        from content_seed.questions_wave20 import QUESTIONS_AR20
        tmax = PublicQuestion._meta.get_field('title').max_length
        titles = [q[1] for q in QUESTIONS_AR20]
        self.assertEqual(len(titles), len(set(titles)))
        for t in titles:
            self.assertLessEqual(len(t), tmax, t)


class Wave21Tests(TestCase):
    def test_wave21_content(self):
        from content_seed import load_articles
        arts = {a['slug']: a for a in load_articles()}
        self.assertGreaterEqual(len(arts) + len(merged_redirects()), 1944)
        for slug in ('khalaqakum-min-nafsin-wahida-meaning-english', 'salawat-on-the-prophet-33-56-meaning-english',
                     'ibrahim-describes-his-lord-26-78-english', 'walasawfa-yutika-rabbuka-meaning-english'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
        # كل مقال إنجليزي في الموجة مربوط بمقال عربي موجود، ومفيش مقال عربي مترجم مرتين
        targets = [a['translation_of'] for a in arts.values() if a.get('translation_of')]
        self.assertEqual(len(targets), len(set(targets)))
        for t in targets:
            self.assertIn(t, arts, t)


class Wave22Tests(TestCase):
    def test_wave22_content(self):
        from content_seed import load_articles
        arts = {a['slug']: a for a in load_articles()}
        self.assertGreaterEqual(len(arts) + len(merged_redirects()), 2042)
        for slug in ('tafsir-ayah-allahu-nuru-as-samawati-wal-ard', 'the-verse-of-light-24-35-meaning-english',
                     'tafsir-ayah-inna-al-muslimina-wal-muslimat', 'enter-islam-completely-2-208-meaning-english'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
        self.assertIn('the-verse-of-light-24-35-meaning-english', merged_redirects())  # اتدمج في صفحة شاملة


class Wave23Tests(TestCase):
    def test_wave23_content(self):
        from content_seed import load_articles
        arts = {a['slug']: a for a in load_articles()}
        self.assertGreaterEqual(len(arts) + len(merged_redirects()), 2150)
        for slug in ('tafsir-ayah-dhalika-al-kitabu-la-rayba-fih', 'this-is-the-book-no-doubt-2-2-english',
                     'tafsir-ayah-inna-kulla-shayin-khalaqnahu-biqadar', 'everything-created-by-measure-54-49-english'):
            r = self.client.get(f'/blog/{slug}/', follow=True)
            self.assertEqual(r.status_code, 200, slug)
        self.assertIn('everything-created-by-measure-54-49-english', merged_redirects())  # اتدمج في صفحة شاملة


class Wave24Tests(TestCase):
    def test_wave24_juz_guides(self):
        import re
        from content_seed import load_articles
        arts = {a['slug']: a for a in load_articles()}
        self.assertGreaterEqual(len(arts) + len(merged_redirects()), 2170)
        for n in range(1, 11):
            ar, en = f'juz-{n}-themes-and-summary', f'juz-{n}-of-the-quran-summary-english'
            self.assertEqual(arts[en]['translation_of'], ar)
            for slug in (ar, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[slug]['body'])), 2000, slug)
        r = self.client.get('/blog/juz-1-themes-and-summary/', follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, '"wordCount"')

    def test_old_slug_alias_redirects(self):
        r = self.client.get('/blog/allah-name-al-awwal-al-akhir-az-zahir-al-batin-meaning/')
        self.assertEqual(r.status_code, 301)
        # الاسم المقابل اتدمج في صفحة شاملة: التحويل يروح للقسم مباشرة (خطوة واحدة)
        self.assertIn(live_slug('allah-names-al-awwal-al-akhir-meaning'), r['Location'])
        r = self.client.get('/blog/allah-name-al-awwal-al-akhir-az-zahir-al-batin-meaning/', follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.redirect_chain), 1)


class Wave25Tests(TestCase):
    def test_wave25_juz_guides(self):
        import re
        from content_seed import load_articles
        arts = {a['slug']: a for a in load_articles()}
        for n in range(11, 17):
            ar, en = f'juz-{n}-themes-and-summary', f'juz-{n}-of-the-quran-summary-english'
            self.assertEqual(arts[en]['translation_of'], ar)
            for slug in (ar, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[slug]['body'])), 2000, slug)
        r = self.client.get('/blog/juz-16-of-the-quran-summary-english/', follow=True)
        self.assertEqual(r.status_code, 200)
        from blog.models import Post
        self.assertIn('/blog/juz-12-of-the-quran-summary-english/',
                      Post.objects.get(slug='juz-11-of-the-quran-summary-english').content)


class Wave26Tests(TestCase):
    def test_wave26_juz_guides(self):
        import re
        from content_seed import load_articles
        arts = {a['slug']: a for a in load_articles()}
        for n in range(17, 21):
            ar, en = f'juz-{n}-themes-and-summary', f'juz-{n}-of-the-quran-summary-english'
            self.assertEqual(arts[en]['translation_of'], ar)
            for slug in (ar, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[slug]['body'])), 2000, slug)
        r = self.client.get('/blog/juz-20-themes-and-summary/', follow=True)
        self.assertEqual(r.status_code, 200)
        from blog.models import Post
        self.assertIn('/blog/juz-17-of-the-quran-summary-english/',
                      Post.objects.get(slug='juz-16-of-the-quran-summary-english').content)


class Wave27Tests(TestCase):
    def test_wave27_juz_guides(self):
        import re
        from content_seed import load_articles
        arts = {a['slug']: a for a in load_articles()}
        for n in range(21, 24):
            ar, en = f'juz-{n}-themes-and-summary', f'juz-{n}-of-the-quran-summary-english'
            self.assertEqual(arts[en]['translation_of'], ar)
            for slug in (ar, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[slug]['body'])), 2000, slug)
        self.assertEqual(self.client.get('/blog/juz-23-of-the-quran-summary-english/', follow=True).status_code, 200)
        from blog.models import Post
        self.assertIn('/blog/juz-21-of-the-quran-summary-english/',
                      Post.objects.get(slug='juz-20-of-the-quran-summary-english').content)


class Wave28Tests(TestCase):
    def test_wave28_juz_guides_and_nav(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        for n in (24, 25):
            ar, en = f'juz-{n}-themes-and-summary', f'juz-{n}-of-the-quran-summary-english'
            self.assertEqual(arts[en]['translation_of'], ar)
            for slug in (ar, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[slug]['body'])), 2000, slug)
        for n in range(1, 24):
            body = Post.objects.get(slug=f'juz-{n}-of-the-quran-summary-english').content
            self.assertIn(f'/blog/juz-{n + 1}-of-the-quran-summary-english/', body, n)


class Wave29Tests(TestCase):
    def test_wave29_juz_guides(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        for n in (26, 27, 28):
            ar, en = f'juz-{n}-themes-and-summary', f'juz-{n}-of-the-quran-summary-english'
            self.assertEqual(arts[en]['translation_of'], ar)
            for slug in (ar, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[slug]['body'])), 2000, slug)
        for n in range(24, 28):
            body = Post.objects.get(slug=f'juz-{n}-of-the-quran-summary-english').content
            self.assertIn(f'/blog/juz-{n + 1}-of-the-quran-summary-english/', body, n)
        self.assertEqual(self.client.get('/blog/juz-28-themes-and-summary/', follow=True).status_code, 200)


class Wave30Tests(TestCase):
    def test_all_thirty_juz_guides_complete(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        for n in range(1, 31):
            ar, en = f'juz-{n}-themes-and-summary', f'juz-{n}-of-the-quran-summary-english'
            self.assertEqual(arts[en]['translation_of'], ar)
            for slug in (ar, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[slug]['body'])), 2000, slug)
                self.assertTrue(Post.objects.filter(slug=slug, status='published').exists(), slug)
            if n < 30:
                self.assertIn(f'/blog/juz-{n + 1}-of-the-quran-summary-english/',
                              Post.objects.get(slug=en).content, n)
        self.assertEqual(self.client.get('/blog/juz-30-of-the-quran-summary-english/', follow=True).status_code, 200)


class Wave31Tests(TestCase):
    def test_juz_hub_links_every_guide_and_back(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        ar, en = 'quran-30-juz-complete-guide', '30-juz-of-the-quran-guide-english'
        self.assertEqual(arts[en]['translation_of'], ar)
        for slug in (ar, en, 'memorizing-juz-and-hizb-starts'):
            self.assertGreaterEqual(len(re.findall(r'\S+', arts[slug]['body'])), 2000, slug)
        hub_ar, hub_en = Post.objects.get(slug=ar).content, Post.objects.get(slug=en).content
        self.assertNotIn('themes-and-summary', hub_en)
        for n in range(1, 31):
            self.assertIn(f'/blog/juz-{n}-themes-and-summary/', hub_ar, n)
            self.assertIn(f'/blog/juz-{n}-of-the-quran-summary-english/', hub_en, n)
            self.assertIn(f'/blog/{ar}/', Post.objects.get(slug=f'juz-{n}-themes-and-summary').content, n)
            self.assertIn(f'/blog/{en}/', Post.objects.get(slug=f'juz-{n}-of-the-quran-summary-english').content, n)
        self.assertEqual(self.client.get(f'/blog/{en}/', follow=True).status_code, 200)


class Wave32Tests(TestCase):
    def test_core_tajweed_articles_expanded(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        for slug in ('noon-sakinah-tanween-rules', 'meem-sakinah-rules'):
            en = slug + '-english'
            self.assertEqual(arts[en]['translation_of'], slug)
            for s in (slug, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[s]['body'])), 2000, s)
                p = Post.objects.get(slug=s)
                self.assertIn('Ikhfa' if s == en else 'الإخفاء', p.content)
            for link in re.findall(r'/blog/([a-z0-9-]+)/', Post.objects.get(slug=en).content):
                self.assertTrue(link.endswith('-english'), (en, link))


class Wave33Tests(TestCase):
    def test_madd_and_qalqalah_expanded(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        for ar, en in (('madd-types-tajweed', 'madd-rules-tajweed-english'), ('qalqalah-rules', 'qalqalah-rules-english')):
            self.assertEqual(arts[en]['translation_of'], ar)
            for s in (ar, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[s]['body'])), 2000, s)
            self.assertIn('ٱلضَّآلِّينَ' if ar.startswith('madd') else 'قطب جد', Post.objects.get(slug=ar).content)
            arabic_slugs = {a['slug'] for a in arts.values() if a.get('category') != 'english'}
            for link in re.findall(r'/blog/([a-z0-9-]+)/', Post.objects.get(slug=en).content):
                self.assertNotIn(link, arabic_slugs, (en, link))


class Wave34Tests(TestCase):
    def test_makharij_expanded_with_full_letter_table(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        self.assertEqual(arts['makharij-al-huruf-english']['translation_of'], 'makharij-al-huruf')
        for s in ('makharij-al-huruf', 'makharij-al-huruf-english'):
            self.assertGreaterEqual(len(re.findall(r'\S+', arts[s]['body'])), 2000, s)
            # جدول الحروف: 28 صف على الأقل
            self.assertGreaterEqual(Post.objects.get(slug=s).content.count('\n| '), 28, s)
        self.assertEqual(arts['learn-tajweed-roadmap-english']['translation_of'], 'learn-tajweed-roadmap')
        for s in ('learn-tajweed-roadmap', 'learn-tajweed-roadmap-english'):
            self.assertGreaterEqual(len(re.findall(r'\S+', arts[s]['body'])), 2000, s)


class Wave35Tests(TestCase):
    def test_hifz_pillars_expanded(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        pairs = (('how-to-memorize-quran-plan', 'how-to-memorize-quran-step-by-step'),
                 ('quran-revision-system', 'quran-revision-system-english'))
        for ar, en in pairs:
            self.assertEqual(arts[en]['translation_of'], ar)
            for s in (ar, en):
                self.assertGreaterEqual(len(re.findall(r'\S+', arts[s]['body'])), 2000, s)
                self.assertTrue(Post.objects.filter(slug=s, status='published').exists(), s)
        self.assertIn('/blog/30-juz-of-the-quran-guide-english/',
                      Post.objects.get(slug='how-to-memorize-quran-step-by-step').content)


class Wave36Tests(TestCase):
    def test_fatiha_mistakes_expanded_and_corrected(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        ar, en = 'common-mistakes-surat-al-fatiha', 'surah-al-fatiha-common-mistakes'
        self.assertEqual(arts[en]['translation_of'], ar)
        for s in (ar, en):
            self.assertGreaterEqual(len(re.findall(r'\S+', arts[s]['body'])), 2000, s)
        # الدال في «اهدنا» مكسورة، فلا قلقلة فيها
        self.assertNotIn('الدال الساكنة في ﴿ٱهۡدِنَا﴾', Post.objects.get(slug=ar).content)
        self.assertNotIn('silent Daal in ﴿ٱهۡدِنَا﴾', Post.objects.get(slug=en).content)


class Wave37Tests(TestCase):
    def test_kids_guides_expanded_and_all_featured_long(self):
        import re
        from content_seed import load_articles
        arts = {a['slug']: a for a in load_articles()}
        self.assertEqual(arts['learn-quran-online-for-kids']['translation_of'], 'teaching-quran-to-kids')
        # كل المقالات المميزة (featured) بقت 2000 كلمة على الأقل
        featured = [s for s, a in arts.items() if a.get('featured') == '1']
        self.assertGreaterEqual(len(featured), 7)
        for s in featured:
            self.assertGreaterEqual(len(re.findall(r'\S+', arts[s]['body'])), 2000, s)


class Wave38Tests(TestCase):
    HUBS = ['tafsir-ayat-index-by-surah', 'tafsir-surahs-index', 'tajweed-applied-index-by-surah',
            'surah-memorization-plans-index', 'quran-topics-encyclopedia', 'allah-names-index',
            'quran-stories-for-kids-index', 'quran-verses-explained-english-index']

    def test_hubs_published_long_and_link_their_series(self):
        import re
        from content_seed import load_articles
        from blog.models import Post
        arts = {a['slug']: a for a in load_articles()}
        for s in self.HUBS:
            self.assertGreaterEqual(len(re.findall(r'\S+', arts[s]['body'])), 2000, s)
            self.assertTrue(Post.objects.filter(slug=s, status='published').exists(), s)
        tafsir = [s for s in arts if s.startswith('tafsir-ayah')]
        hub = Post.objects.get(slug='tafsir-ayat-index-by-surah').content
        for s in tafsir:
            self.assertIn(f'/blog/{s}/', hub, s)
        topics = [s for s, a in arts.items() if s.endswith('-in-the-quran') and a['category'] != 'english']
        hub = Post.objects.get(slug='quran-topics-encyclopedia').content
        for s in topics:
            self.assertIn(f'/blog/{s}/', hub, s)
        self.assertContains(self.client.get('/site-index/'), '/blog/quran-topics-encyclopedia/')

    def test_refresh_bumps_updated_at(self):
        from django.apps import apps as global_apps
        from blog.models import Post
        from content_seed.seeding import refresh_articles
        p = Post.objects.get(slug='makharij-al-huruf')
        Post.objects.filter(pk=p.pk).update(content='x')
        before = Post.objects.get(pk=p.pk).updated_at
        refresh_articles(global_apps, ['makharij-al-huruf'])
        self.assertGreater(Post.objects.get(pk=p.pk).updated_at, before)


class QuestionsWave21Tests(TestCase):
    def test_thousand_questions_and_juz_answers_link_guides(self):
        from qna.models import PublicQuestion
        self.assertGreaterEqual(PublicQuestion.objects.filter(status='approved').count(), 1000)
        q = PublicQuestion.objects.get(title='من أين يبدأ الجزء الخامس عشر من القرآن وما أهم موضوعاته؟')
        self.assertIn('/blog/juz-15-themes-and-summary/', q.official_answer.answer_text)
        q = PublicQuestion.objects.get(title='Where does Juz 30 of the Quran start, and what are its main themes?')
        self.assertIn('/blog/juz-30-of-the-quran-summary-english/', q.official_answer.answer_text)
        self.assertEqual(self.client.get(f'/questions/question/{q.slug}/').status_code, 200)


class RelatedPostsTests(TestCase):
    def test_related_posts_vary_and_match_topic(self):
        from blog.models import Post
        from blog.related import related_posts
        p = Post.objects.indexable().filter(category__slug='quran-life').order_by('pk')[5]
        rel = related_posts(p)
        self.assertEqual(len(rel), 4)
        self.assertNotIn(p, rel)
        self.assertTrue(all(r.category_id == p.category_id for r in rel))
        # مقالين مختلفين في نفس التصنيف مايرجعوش نفس القايمة (قبل كده كانت أحدث 3 للكل)
        q = Post.objects.indexable().filter(category__slug='quran-life').order_by('pk')[40]
        self.assertNotEqual([x.pk for x in rel], [x.pk for x in related_posts(q)])

    def test_detail_has_prev_next_and_related(self):
        from blog.models import Post
        from blog.related import prev_next
        # السابق/التالي بيتنقلوا بين المقالات الطويلة (indexable) بس
        p = next(x for x in Post.objects.indexable() if all(prev_next(x)))
        r = self.client.get(f'/blog/{p.slug}/', follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'rel="prev"')
        self.assertContains(r, 'rel="next"')
        self.assertContains(r, 'related-title')

    def test_related_questions_vary(self):
        from qna.related import related_question_ids
        qs = list(PublicQuestion.objects.filter(status='approved', category__isnull=False).order_by('pk')[:40])
        lists = {tuple(related_question_ids(q)) for q in qs}
        self.assertGreater(len(lists), 10)
        q = qs[5]
        from django.urls import reverse
        r = self.client.get(reverse('qna:question_detail', args=[q.slug]))
        self.assertEqual(r.status_code, 200)
        self.assertGreater(len(r.context['related_questions']), 0)



class MergedPageTitleTests(TestCase):
    """عناوين الصفحات الشاملة «المجموعة: مقال وغيرها» لازم <title> بتاعها مايتكررش بين صفحات المجموعة."""
    def test_merged_titles_keep_part_of_subtitle(self):
        from core.templatetags.content_tags import _clip_title
        a = _clip_title('الصحابة والتابعون مع القرآن: عبد الله بن عمرو بن العاص والقرآن وغيرها')
        b = _clip_title('الصحابة والتابعون مع القرآن: جعفر بن أبي طالب وسورة مريم وغيرها')
        self.assertNotEqual(a, b)
        self.assertLessEqual(max(len(a), len(b)), 60)
        self.assertNotIn('وغيرها', a + b)


class FaqSchemaAndFullTafsirTests(TestCase):
    def test_article_with_faq_section_has_faqpage_jsonld(self):
        import json, re
        r = self.client.get('/blog/tafsir-surat-al-ikhlas-kamila/')
        blocks = [b for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', r.content.decode(), re.S) if 'FAQPage' in b]
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        self.assertGreaterEqual(len(data['mainEntity']), 2)
        self.assertTrue(all(q['acceptedAnswer']['text'] for q in data['mainEntity']))

    def test_english_full_tafsir_index_links_articles(self):
        r = self.client.get('/blog/quran-surahs-full-tafsir-english-index/')
        self.assertContains(r, '/blog/surah-al-mulk-full-tafsir-english/')
        r = self.client.get('/blog/surah-al-mulk-full-tafsir-english/')
        self.assertContains(r, '/blog/quran-surahs-full-tafsir-english-index/')

    def test_old_articles_link_full_tafsir(self):
        from blog.models import Post
        self.assertTrue(Post.objects.filter(content__contains='/blog/tafsir-surat-al-mulk-kamila/').exclude(slug__in=['tafsir-surahs-index', 'tafsir-surat-al-mulk-kamila']).exists())


class SeoLimitsAndQuranLinksTests(TestCase):
    def test_title_and_description_limits(self):
        import html, re
        for url in ('/', '/blog/', '/blog/anam-ten-commandments/', '/blog/category/hifz/', '/quran/2/'):
            t = self.client.get(url).content.decode()
            title = html.unescape(re.search(r'<title>(.*?)</title>', t, re.S).group(1).strip())
            desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', t, re.S).group(1))
            self.assertLessEqual(len(title), 60, url)
            self.assertTrue(120 <= len(desc) <= 160, (url, len(desc)))
            self.assertEqual(t.count('<h1'), 1, url)
            self.assertEqual(t.count('rel="canonical"'), 1, url)

    def test_surah_page_links_articles_and_back(self):
        r = self.client.get('/quran/49/')
        # صفحة السورة بتلينك على التفسير الكامل للسورة، وأقسام الصفحات الشاملة اللي عن السورة
        self.assertContains(r, '/blog/tafsir-surat-al-hujurat-kamila/')
        self.assertContains(r, '/blog/tafsir-ayah-ijtanibu-kathiran-min-az-zann/#')
        self.assertContains(r, 'بصوت كبار القراء')
        r = self.client.get('/blog/tafsir-surat-al-hujurat-kamila/')
        self.assertContains(r, '/quran/49/')
        r = self.client.get(f"/blog/{live_slug('tafsir-surat-al-hujurat')}/")
        self.assertContains(r, '/quran/49/')

    def test_indexnow_key_is_public(self):
        from django.conf import settings
        r = self.client.get(f'/{settings.INDEXNOW_KEY}.txt')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r.headers)


class IndexNowEndpointsTests(TestCase):
    def test_batch_posts_to_indexnow_and_bing(self):
        from unittest import mock
        from core import indexnow
        resp = mock.Mock(status_code=200)
        with mock.patch('core.indexnow.requests.post', return_value=resp) as post:
            self.assertTrue(indexnow.send_indexnow_batch(['https://alagme.com/blog/x/']))
        hosts = [c.args[0] for c in post.call_args_list]
        self.assertIn('https://api.indexnow.org/indexnow', hosts)
        self.assertIn('https://www.bing.com/indexnow', hosts)
        self.assertIn('https://yandex.com/indexnow', hosts)

    def test_bing_verification_meta_only_when_set(self):
        self.assertNotContains(self.client.get('/'), 'msvalidate.01')
        with self.settings(BING_SITE_VERIFICATION='ABC123'):
            self.assertContains(self.client.get('/'), '<meta name="msvalidate.01" content="ABC123">')


class VarcharLimitsTests(TestCase):
    """SQLite مابيطبقش max_length لكن Postgres (الإنتاج) بيرفض أي قيمة أطول وبيوقع الـ migration كلها.
    (slug مقال طوله 54 والحد 50 وقّع الموقع كله بعد الدفعة 13)"""
    def test_seeded_values_fit_postgres_limits(self):
        from django.apps import apps
        over = []
        for label in ('blog', 'qna'):
            for M in apps.get_app_config(label).get_models():
                fields = [f for f in M._meta.fields if getattr(f, 'max_length', None)
                          and f.get_internal_type() in ('CharField', 'SlugField', 'URLField', 'EmailField')]
                for o in M.objects.all():
                    for f in fields:
                        v = getattr(o, f.attname) or ''
                        if len(v) > f.max_length:
                            over.append((M.__name__, f.name, f.max_length, len(v), str(v)[:60]))
        self.assertEqual(over, [])


class SeoBoostTests(TestCase):
    """خريطة الموقع فيها كل المقالات وصورها، وصفحات التصنيفات والـ404 سليمة للسيو"""
    def test_sitemap_lists_every_post_with_image(self):
        from django.core.cache import cache
        cache.clear()
        r = self.client.get('/sitemap.xml')
        root = ET.fromstring(r.content)
        locs = {e.text for e in root.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
        # المقالات الطويلة بس في الخريطة؛ القصيرة عليها noindex ومش موجودة
        posts = Post.objects.indexable()
        self.assertGreater(posts.count(), 200)
        for p in posts:
            self.assertIn(f'https://alagme.com/blog/{p.slug}/', locs)
        for p in Post.objects.published().exclude(pk__in=posts.values('pk'))[:50]:
            self.assertNotIn(f'https://alagme.com/blog/{p.slug}/', locs)
        from qna.models import PublicQuestion
        from qna.hubs import hub_pages, hub_url
        from urllib.parse import unquote
        from qna.models import PublicQuestion
        qlocs = [unquote(l).split('/questions/question/')[1].strip('/') for l in locs if '/questions/question/' in l]
        # الأسئلة الفردية في الخريطة بس لو إجابتها اتوسعت وبقت مفتوحة لجوجل
        self.assertTrue(all(PublicQuestion.objects.get(slug=s).is_indexable for s in qlocs))
        for cat, page, _ in hub_pages():
            self.assertIn('https://alagme.com' + hub_url(cat, page), locs)
        for path in ['/en/', '/en/pricing/', '/en/contact/', '/videos/']:
            self.assertIn('https://alagme.com' + path, locs)
        images = list(root.iter('{http://www.google.com/schemas/sitemap-image/1.1}loc'))
        self.assertEqual(len(images), posts.exclude(cloud_url__isnull=True).exclude(cloud_url='').count())

    def test_qna_category_pages_have_own_title_and_crumbs(self):
        t1 = self.client.get('/questions/?category=hifz').content.decode()
        t2 = self.client.get('/questions/?category=kids').content.decode()
        title = lambda t: re.search(r'<title>(.*?)</title>', t, re.S).group(1)
        self.assertNotEqual(title(t1), title(t2))
        self.assertIn('الحفظ والمراجعة', title(t1))
        self.assertNotIn('"FAQPage"', t1)  # الأسئلة من الزوار: QAPage في صفحة السؤال بس
        for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t1, re.S):
            json.loads(blk)

    def test_custom_404_is_noindex(self):
        r = self.client.get('/no-such-page-at-all/')
        self.assertEqual(r.status_code, 404)
        self.assertContains(r, 'noindex', status_code=404)
        self.assertContains(r, '/blog/', status_code=404)

    def test_plain_keeps_table_rows(self):
        from core.templatetags.content_tags import plain
        self.assertEqual(plain('أمثلة:\n| أ | ب |\n|---|---|\n| **ج** | د |'), 'أمثلة:\nأ - ب\nج - د')


class SitemapResilienceTests(TestCase):
    def test_healthz_ok_on_any_host(self):
        r = self.client.get('/healthz', HTTP_HOST='healthcheck.railway.app')
        self.assertEqual(r.status_code, 200)

    def test_bad_slug_post_does_not_break_sitemap(self):
        from django.core.cache import cache
        cache.clear()
        p = Post.objects.indexable().first()
        Post.objects.filter(pk=p.pk).update(slug='bad slug؟')
        r = self.client.get('/sitemap.xml')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('bad slug', r.content.decode())
        self.assertGreater(r.content.decode().count('<url>'), 300)


class EngagementToolsTests(TestCase):
    """مشغل التلاوة واختبار الحفظ ودعوة الحجز في المقالات + صفحة متابعة الحفظ"""

    def test_full_tafsir_has_player_quiz_and_mid_cta(self):
        for url in ('/blog/tafsir-surat-al-kahf-kamila/', '/blog/surah-al-kahf-full-tafsir-english/'):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertContains(r, 'class="surah-listen" data-surah="18" data-count="110"')
            self.assertContains(r, 'class="hifz-quiz"')
            self.assertContains(r, 'mid-cta')
            self.assertContains(r, '/quran/18/')
        r = self.client.get('/blog/surah-al-kahf-full-tafsir-english/')
        self.assertContains(r, 'Copy link')
        self.assertContains(r, 'Listen to the surah while you read')

    def test_short_surah_has_no_quiz(self):
        r = self.client.get('/blog/tafsir-surat-al-kawthar-kamila/', follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'class="hifz-quiz"')

    def test_tracker_page_and_sitemap(self):
        r = self.client.get('/quran/hifz-tracker/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'id="ht-list"')
        self.assertContains(r, 'سورة الناس')
        self.assertNotIn('noindex', r.get('X-Robots-Tag', ''))
        self.assertContains(self.client.get('/sitemap.xml'), '/quran/hifz-tracker/')
        self.assertContains(self.client.get('/quran/18/'), 'class="hifz-quiz"')


class EnglishSiteTests(TestCase):
    """النسخة الإنجليزية /en/: LTR، hreflang متبادل، زرار تبديل اللغة، والحجز بيشتغل"""
    def test_english_pages_ltr_and_paired(self):
        for path, ar in [('/en/', '/'), ('/en/pricing/', '/pricing/'), ('/en/about/', '/about/'),
                         ('/en/contact/', '/contact/'), ('/en/quran/', '/quran/'), ('/en/blog/', '/blog/'),
                         ('/en/privacy-policy/', '/privacy-policy/'), ('/en/terms/', '/terms/'),
                         ('/en/quality-standards/', '/quality-standards/'), ('/en/editorial-policy/', '/editorial-policy/')]:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, path)
            self.assertContains(r, '<html lang="en" dir="ltr">', msg_prefix=path)
            self.assertContains(r, f'hreflang="ar" href="https://alagme.com{ar}"', msg_prefix=path)
            self.assertNotIn('X-Robots-Tag', r.headers, path)
            back = self.client.get(ar)
            self.assertContains(back, f'hreflang="en" href="https://alagme.com{path}"', msg_prefix=ar)

    def test_english_booking(self):
        from accounts.models import TrialBooking
        r = self.client.post('/en/contact/', {'name': 'John Smith', 'country': 'UK', 'gender': 'male',
                                              'phone': '+447700900123', 'email': '', 'notes': 'age 9'})
        self.assertRedirects(r, '/en/contact/thank-you/')
        self.assertTrue(TrialBooking.objects.filter(name='John Smith', notes__startswith='[EN site]').exists())
        bad = self.client.post('/en/contact/', {'name': ''})
        self.assertContains(bad, 'This field is required')

    def test_english_post_uses_english_chrome(self):
        p = Post.objects.indexable().filter(category__slug='english').first()
        r = self.client.get(f'/blog/{p.slug}/')
        self.assertContains(r, 'dir="ltr"')
        self.assertContains(r, 'Free trial class')


class VideoLibraryTests(TestCase):
    def test_video_pages(self):
        from videos.models import Video
        v = Video.objects.create(youtube_url='https://youtu.be/yUpz_m5kWBE?t=3', title='شرح القلقلة للأطفال',
                                 description='درس مبسط', duration='5:07', category='tajweed')
        self.assertEqual(v.youtube_id, 'yUpz_m5kWBE')
        self.assertEqual(v.iso_duration, 'PT5M7S')
        r = self.client.get(v.get_absolute_url())
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, '"@type":"VideoObject"')
        self.assertContains(r, 'PT5M7S')
        lst = self.client.get('/videos/')
        self.assertContains(lst, v.title)
        self.assertNotIn('X-Robots-Tag', lst.headers)
        self.assertContains(self.client.get('/'), v.get_absolute_url())
        short = Video.objects.create(youtube_url='https://www.youtube.com/shorts/aqz-KE-bpKQ', title='x')
        self.assertTrue(short.is_short)


class SalaryByLessonCountTests(TestCase):
    def test_pay_by_count(self):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        from core.models import Teacher, TeacherSalaryRecord
        admin = User.objects.create_superuser('boss', 'b@x.com', 'pw')
        self.client.force_login(admin)
        t = Teacher.objects.create(name='أ. سارة', lesson_rate=25)
        r = self.client.post(reverse('add_salary_record'), {'teacher': t.pk, 'lessons_count': '13', 'lesson_rate': '25',
                                                           'bonus': '10', 'deduction': '0'})
        self.assertEqual(r.status_code, 302)
        rec = TeacherSalaryRecord.objects.get(teacher=t)
        self.assertEqual(float(rec.base_amount), 325.0)
        self.assertEqual(rec.lessons_count, 13)
        self.assertEqual(rec.net_amount(), 335.0)
        page = self.client.get(reverse('add_salary_record'))
        self.assertContains(page, 'name="lessons_count"')


class ChannelVideosTests(TestCase):
    def test_channel_videos_seeded_with_descriptions(self):
        from videos.models import Video
        from videos.channel_seed import VIDEOS
        self.assertEqual(Video.objects.filter(youtube_id__in=[v['youtube_url'].rsplit('/', 1)[-1].split('=')[-1] for v in VIDEOS]).count(), len(VIDEOS))
        for v in Video.objects.filter(is_published=True):
            self.assertGreater(len(v.description), 120, v.slug)
            self.assertNotIn('#', v.title)
            r = self.client.get(v.get_absolute_url())
            self.assertEqual(r.status_code, 200)
            self.assertNotContains(r, 'noindex')

    def test_sync_adds_new_channel_videos_only(self):
        from unittest import mock
        from django.core.management import call_command
        from videos.models import Video
        feed = '''<?xml version="1.0"?><feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns:media="http://search.yahoo.com/mrss/" xmlns="http://www.w3.org/2005/Atom">
<entry><yt:videoId>G2aixqFDz8U</yt:videoId><title>old</title><link rel="alternate" href="https://www.youtube.com/watch?v=G2aixqFDz8U"/><published>2026-09-14T17:36:41+00:00</published><media:group><media:description/></media:group></entry>
<entry><yt:videoId>NEWvid12345</yt:videoId><title>شرح القلقلة للأطفال #اكسبلور</title><link rel="alternate" href="https://www.youtube.com/shorts/NEWvid12345"/><published>2026-11-20T10:00:00+00:00</published><media:group><media:description/></media:group></entry>
</feed>'''.encode()
        resp = mock.Mock(content=feed, raise_for_status=lambda: None)
        before = Video.objects.count()
        with mock.patch('requests.get', return_value=resp):
            call_command('sync_youtube_channel')
            call_command('sync_youtube_channel')
        self.assertEqual(Video.objects.count(), before + 1)
        v = Video.objects.get(youtube_id='NEWvid12345')
        self.assertEqual(v.title, 'شرح القلقلة للأطفال')
        self.assertEqual(v.category, 'tajweed')
        self.assertTrue(v.is_short)
        self.assertIn('منصة العجمي', v.description)


class GscSyncTests(TestCase):
    """Search Console التلقائي: من غير نت، بنقلّد ردود جوجل"""

    class _Resp:
        def __init__(self, code=200, data=None):
            self.status_code, self._d = code, data or {}

        def json(self):
            return self._d

        def raise_for_status(self):
            if self.status_code >= 400:
                raise RuntimeError(self.status_code)

    class _Session:
        def __init__(self, results):
            self.results, self.put_urls, self.inspected = results, [], []

        def put(self, url, timeout=None):
            self.put_urls.append(url)
            return GscSyncTests._Resp(204)

        def post(self, url, json=None, timeout=None):
            self.inspected.append(json['inspectionUrl'])
            res = self.results(json['inspectionUrl'])
            if res is None:
                return GscSyncTests._Resp(429)
            return GscSyncTests._Resp(200, {'inspectionResult': {'indexStatusResult': res}})

    def _run(self, results, urls, limit=10):
        from unittest import mock
        from core import gsc
        sess = self._Session(results)
        with mock.patch.object(gsc, 'session', return_value=sess), \
                mock.patch.object(gsc, 'sitemap_urls', return_value={u: None for u in urls}):
            out = gsc.run(limit=limit, report=False)
        return sess, out

    def test_submits_sitemap_and_records_status(self):
        from core.models import GscUrlStatus
        urls = ['https://alagme.com/a/', 'https://alagme.com/b/', 'https://alagme.com/c/']

        def res(u):
            if u.endswith('/a/'):
                return {'verdict': 'PASS', 'coverageState': 'Submitted and indexed', 'indexingState': 'INDEXING_ALLOWED',
                        'pageFetchState': 'SUCCESSFUL', 'lastCrawlTime': '2026-11-01T10:00:00Z'}
            if u.endswith('/b/'):
                return {'verdict': 'NEUTRAL', 'coverageState': 'Discovered - currently not indexed'}
            return {'verdict': 'FAIL', 'coverageState': "Excluded by 'noindex' tag",
                    'indexingState': 'BLOCKED_BY_META_TAG', 'pageFetchState': 'SUCCESSFUL'}

        sess, (checked, problems) = self._run(res, urls)
        self.assertEqual(checked, 3)
        self.assertIn('sitemap.xml', sess.put_urls[0])
        self.assertIn('sc-domain%3Aalagme.com', sess.put_urls[0])
        self.assertTrue(GscUrlStatus.objects.get(url=urls[0]).indexed)
        self.assertEqual(GscUrlStatus.objects.get(url=urls[1]).problem, '')  # لسه ماتفهرستش ≠ مشكلة
        self.assertEqual(GscUrlStatus.objects.get(url=urls[2]).problem, 'عليها noindex')
        self.assertEqual(problems, [(urls[2], 'عليها noindex')])

    def test_quota_stops_and_recent_not_rechecked(self):
        from core.models import GscUrlStatus
        urls = [f'https://alagme.com/p{i}/' for i in range(5)]
        calls = {'n': 0}

        def res(u):
            calls['n'] += 1
            return None if calls['n'] > 2 else {'verdict': 'PASS', 'coverageState': 'Submitted and indexed'}

        _, (checked, _) = self._run(res, urls)
        self.assertEqual(checked, 2)
        self.assertEqual(GscUrlStatus.objects.count(), 2)
        # المرة الجاية: اللي اتفحص حالًا (ومتفهرس) مايتفحصش تاني، والباقي ياخد الأولوية
        sess, _ = self._run(lambda u: {'verdict': 'PASS'}, urls)
        self.assertEqual(sorted(sess.inspected), sorted(urls[2:]))

    def test_not_configured_is_reported_not_crashing(self):
        import os
        from io import StringIO
        from unittest import mock
        from django.core.management import call_command
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(('FIREBASE', 'GSC_CREDENTIALS', 'GOOGLE_CREDENTIALS'))}
        err = StringIO()
        with mock.patch.dict(os.environ, env, clear=True):
            call_command('gsc_sync', stderr=err, stdout=StringIO())
        self.assertIn('GSC مش متظبط', err.getvalue())

    def test_real_sitemap_urls_are_absolute(self):
        from core import gsc
        urls = gsc.sitemap_urls()
        self.assertTrue(urls)
        self.assertTrue(all(u.startswith('https://') for u in urls))


class BookingAndPricingTests(TestCase):
    """الأسعار بالعملات، صفحات الدول، الحجز على خطوتين، ومصدر الحجز"""

    def test_prices(self):
        # الحصة 40 دقيقة بـ 4 دولار وما يعادلها (ما عدا مصر)، كل رقم صحيح، والباقة = سعر الحصة × العدد
        from core.pricing import class_price, package_price, quote, table
        self.assertEqual([r[1] for r in table('USD')], ['16', '32', '48'])
        self.assertTrue(all(r[1].isdigit() and r[2].isdigit() for c in ('SAR', 'KWD', 'GBP', 'EUR', 'CAD') for r in table(c)))
        self.assertEqual(class_price('SAR'), 15)
        self.assertEqual(package_price('SAR', 8), 120)
        self.assertEqual([r[1] for r in table('EGP')], ['200', '350', '500'])
        self.assertEqual(str(package_price('EGP', 12, 60)), '1000')
        self.assertEqual(quote('SAR'), 'ريال سعودي: الحصة 15 · 4 حصص 60 · 8 حصص 120 · 12 حصة 180')
        self.assertEqual(quote('XXX'), quote('USD'))

    def test_no_prices_on_the_site(self):
        # الأسعار اتشالت من الموقع (10 ديسمبر 2026): المشرف بيقولها بعد الحلقة التجريبية
        for url in (reverse('pricing'), '/en/pricing/', '/fr/programmes/', '/online-quran/saudi-arabia/',
                    '/online-quran/egypt/', '/en/online-quran-classes/usa/', '/level-test/', '/about/'):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertNotContains(r, '{#', msg_prefix=url)  # تعليق قالب على أكتر من سطر بيظهر للزوار
            self.assertNotContains(r, 'الأسعار', msg_prefix=url)
            self.assertNotContains(r, 'data-price-table')
            self.assertNotContains(r, '"price":')
            for cur in ('ريال سعودي', 'دولار أمريكي', 'جنيه مصري', 'السعر الشهري', 'Monthly price'):
                self.assertNotContains(r, cur, msg_prefix=url)
            self.assertNotRegex(r.content.decode(), r'\d+\s*(US dollars|USD|SAR|\$)')
        self.assertContains(self.client.get(reverse('pricing')), 'data-price-ask')

    def test_country_pages(self):
        from core.countries import COUNTRIES
        self.assertEqual(self.client.get(reverse('countries')).status_code, 200)
        for c in COUNTRIES:
            r = self.client.get(reverse('country_page', args=[c['slug']]))
            self.assertEqual(r.status_code, 200, c['slug'])
            self.assertContains(r, 'data-price-ask')
            self.assertNotContains(r, 'متاح؟')  # جدول المواعيد المتاحة اتشال: المواعيد على حسب رغبة الطالب
        self.assertEqual(self.client.get('/online-quran/narnia/').status_code, 404)
        egypt = self.client.get('/online-quran/egypt/')
        self.assertNotContains(egypt, '>200<')
        self.assertContains(egypt, 'إنت تختار الأيام')  # بطاقات المواعيد على حسب رغبة الطالب

    def test_two_step_booking_and_source(self):
        import json
        from accounts.models import TrialBooking
        first = json.dumps({'l': '/blog/x/', 'r': 'https://www.google.com/', 'u': '', 'c': ''})
        r = self.client.post(reverse('booking_start'), {'name': 'أم سلمى', 'phone': '+966500000000', 'trk_first': first,
                                                        'trk_prev': '/blog/x/', 'ref': 'article-end', 'program': 'nourania'})
        self.assertEqual(r.status_code, 200)
        token = r.json()['token']
        b = TrialBooking.objects.get(phone='+966500000000')
        self.assertFalse(b.is_complete)
        self.assertEqual((b.source, b.from_page, b.cta, b.program), ('google', '/blog/x/', 'article-end', 'nourania'))
        r = self.client.post(reverse('contact'), {'name': 'أم سلمى', 'phone': '+966500000000', 'country': 'السعودية',
                                                  'gender': 'female', 'booking_token': token, 'trk_first': first,
                                                  'trk_prev': '/blog/x/', 'ref': 'article-end'})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(TrialBooking.objects.filter(phone='+966500000000').count(), 1)
        b.refresh_from_db()
        self.assertTrue(b.is_complete)
        self.assertEqual(b.gender, 'female')
        self.assertEqual(b.price_currency, 'USD')  # زائر من غير بلد معروف: السعر بالدولار
        self.assertTrue(b.price_quote.startswith('دولار أمريكي: الحصة 4 '))
        # الحقل المخفي (بوت) بيترفض
        self.assertEqual(self.client.post(reverse('booking_start'), {'name': 'x', 'phone': '0100000000', 'website': 'y'}).status_code, 400)

    def test_source_classifier(self):
        from accounts.tracking import classify
        self.assertEqual(classify('', '', 'gclid'), 'google_ads')
        self.assertEqual(classify('', 'facebook|paid|nov', 'fbclid'), 'facebook_ads')
        self.assertEqual(classify('https://l.facebook.com/', '', ''), 'facebook')
        self.assertEqual(classify('https://www.bing.com/', '', ''), 'bing')
        self.assertEqual(classify('', '', ''), 'direct')

    def test_sources_report_admin(self):
        from django.contrib.auth import get_user_model
        U = get_user_model()
        admin = U.objects.create_superuser('adm_src', 'a@example.com', 'x-pass-123')
        self.client.force_login(admin)
        self.assertEqual(self.client.get(reverse('admin:trialbooking_sources')).status_code, 200)

    def test_gsc_performance_sync(self):
        from core import gsc
        from core.models import GscPagePerformance

        class FakeResp:
            def raise_for_status(self):
                pass

            def json(self):
                return {'rows': [
                    {'keys': ['https://alagme.com/blog/a/', 'تحفيظ'], 'clicks': 1, 'impressions': 500, 'position': 3.0},
                    {'keys': ['https://alagme.com/blog/a/', 'قرآن'], 'clicks': 0, 'impressions': 100, 'position': 5.0},
                    {'keys': ['https://alagme.com/blog/b/', 'تجويد'], 'clicks': 20, 'impressions': 100, 'position': 2.0},
                ]}

        class FakeSession:
            def post(self, *a, **k):
                return FakeResp()

        self.assertEqual(gsc.sync_performance(FakeSession()), 2)
        top = GscPagePerformance.objects.first()
        self.assertEqual(top.url, 'https://alagme.com/blog/a/')
        self.assertEqual(top.impressions, 600)
        self.assertIn('تحفيظ (500)', top.top_queries)

    def test_gsc_visible_pages_sync(self):
        from core import gsc
        from core.models import GscVisiblePath
        GscVisiblePath.objects.create(path='/old/', impressions=3)
        rows = {'rows': [
            {'keys': ['https://alagme.com/quran/2/255/'], 'clicks': 4, 'impressions': 90},
            {'keys': ['https://alagme.com/quran/2/255/#tafsir'], 'clicks': 1, 'impressions': 10},
            {'keys': ['https://alagme.com/blog/a/?utm=x'], 'clicks': 0, 'impressions': 5},
        ]}

        class R:
            def __init__(self, d):
                self.d = d

            def raise_for_status(self):
                pass

            def json(self):
                return self.d

        class S:
            def __init__(self, d):
                self.d, self.sent = d, []

            def post(self, url, json=None, timeout=None):
                self.sent.append(json)
                return R(self.d)

        sess = S(rows)
        self.assertEqual(gsc.sync_visible(sess), 2)
        self.assertEqual(sess.sent[0]['dimensions'], ['page'])
        self.assertEqual(GscVisiblePath.objects.get(path='/quran/2/255/').impressions, 100)
        self.assertTrue(GscVisiblePath.objects.filter(path='/blog/a/').exists())
        # صفحة ظهرت قبل كده وخرجت من النافذة بتفضل (عشان صفحة الآية متتقفلش noindex)
        self.assertTrue(GscVisiblePath.objects.filter(path='/old/').exists())
        self.assertEqual(gsc.sync_visible(S({'rows': []})), 0)   # رد فاضي: منمسحش اللي عندنا
        self.assertEqual(GscVisiblePath.objects.count(), 3)

    def test_article_cta_matches_topic(self):
        from types import SimpleNamespace
        from blog.cta import topic_for
        P = lambda t, c='': SimpleNamespace(title=t, slug='', category=SimpleNamespace(slug=c))
        self.assertEqual(topic_for(P('أحكام النون الساكنة والتنوين')), 'tajweed')
        self.assertEqual(topic_for(P('كيف أحفظ القرآن لطفلي')), 'kids')
        self.assertEqual(topic_for(P('خطة حفظ سورة البقرة')), 'hifz')
        self.assertEqual(topic_for(P('تفسير سورة الكهف')), 'general')
        r = self.client.get('/blog/noon-sakinah-tanween-rules/')
        self.assertContains(r, 'program=ghiras&amp;ref=article-end')


class LevelTestAndAlertsTests(TestCase):
    def test_level_test(self):
        r = self.client.get(reverse('level_test'))
        self.assertContains(r, 'type="radio"')
        self.assertNotContains(r, 'noindex')
        r = self.client.get(reverse('level_test') + '?who=kid&reading=none&memorized=little&goal=hifz&times=2')
        self.assertContains(r, 'البداية النورانية')
        self.assertContains(r, 'noindex, follow')
        self.assertContains(r, 'program=nourania&amp;ref=level-test')
        r = self.client.get(reverse('level_test') + '?who=adult&reading=none&memorized=little&goal=hifz&times=1')
        self.assertContains(r, 'نور البيان')

    def test_english_country_pages(self):
        from core.countries import EN
        for slug in EN:
            r = self.client.get(f'/en/online-quran-classes/{slug}/')
            self.assertEqual(r.status_code, 200, slug)
            self.assertContains(r, f'/online-quran/{slug}/')  # hreflang للنسخة العربي
        self.assertEqual(self.client.get('/en/online-quran-classes/egypt/').status_code, 404)

    def test_abandoned_booking_alert_once(self):
        from datetime import timedelta
        from unittest import mock
        from django.utils import timezone
        from accounts.booking_alerts import notify_abandoned
        from accounts.models import TrialBooking
        b = TrialBooking.objects.create(name='x', phone='0100000000', is_complete=False)
        TrialBooking.objects.filter(pk=b.pk).update(created_at=timezone.now() - timedelta(minutes=15))
        TrialBooking.objects.create(name='y', phone='0100000001', is_complete=False)  # لسه جديد
        with mock.patch('accounts.notifications.send_admin_notification') as send:
            self.assertEqual(notify_abandoned(), 1)
            self.assertEqual(notify_abandoned(), 0)
            self.assertEqual(send.call_count, 1)


class RamadanChallengeCertificateTests(TestCase):
    def test_pages_render_and_indexed(self):
        for name in ('ramadan', 'juz_amma_challenge', 'quran_certificate'):
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 200, name)
            self.assertNotContains(r, 'noindex')
        sm = self.client.get('/sitemap.xml').content.decode()
        for path in ('/ramadan/', '/quran/juz-amma-challenge/', '/quran/certificate/'):
            self.assertIn(path, sm)

    def test_challenge_plan_covers_juz_amma(self):
        from learning.challenge import plan
        from learning.quran import ayah_count
        days = plan()
        self.assertEqual(len(days), 30)
        covered = {}
        for d in days:
            for it in d['items']:
                covered.setdefault(it['surah'], set()).update(range(it['from'], it['to'] + 1))
        for s in range(78, 115):
            self.assertEqual(covered[s], set(range(1, ayah_count(s) + 1)), s)
        self.assertEqual(days[0]['items'][0]['surah'], 114)


class SerpTitleTests(TestCase):
    def test_cuts_long_title_at_clause(self):
        from core.templatetags.content_tags import serp_title
        t = 'سورة الأنبياء للأطفال: من الماء كل شيء حي، وإبراهيم والأصنام، ويا نار كوني بردًا وسلامًا'
        self.assertEqual(serp_title(t), 'سورة الأنبياء للأطفال: من الماء كل شيء حي، وإبراهيم والأصنام')

    def test_keeps_short_or_unsafe_titles(self):
        from core.templatetags.content_tags import serp_title
        self.assertEqual(serp_title('عنوان قصير'), 'عنوان قصير')
        quoted = 'تفسير آية «ما أصاب من مصيبة إلا بإذن الله ومن يؤمن بالله يهد قلبه» للأطفال والكبار'
        self.assertEqual(serp_title(quoted), quoted)

    def test_compilation_titles_lead_with_the_topic(self):
        # «تصنيف عام: موضوع وغيرها» كان بيتقص للتصنيف بس، فصفحات كتير بنفس العنوان في جوجل
        from core.templatetags.content_tags import serp_title
        self.assertEqual(serp_title('Practical Guides to Learning the Quran: How the Quran Was Compiled and More'),
                         'How the Quran Was Compiled')
        self.assertEqual(serp_title('الصحابة والتابعون مع القرآن: جعفر بن أبي طالب وسورة مريم وغيرها'),
                         'جعفر بن أبي طالب وسورة مريم')
        self.assertEqual(serp_title('Surah At-Takathur for Kids: Wanting More and More'), 'Surah At-Takathur for Kids: Wanting More and More')

    def test_no_duplicate_serp_titles(self):
        from blog.models import Post
        from core.templatetags.content_tags import serp_title
        titles = [serp_title(p.title) for p in Post.objects.all()]
        dups = {t for t in titles if titles.count(t) > 1}
        self.assertFalse(dups)


class SeoOpportunitiesTests(TestCase):
    def test_staff_page(self):
        from django.contrib.auth import get_user_model
        from core.models import GscPagePerformance
        u = get_user_model().objects.create_superuser('seo', 'seo@example.com', 'x')
        GscPagePerformance.objects.create(url='https://alagme.com/quran/for-kids/', impressions=900, clicks=3,
                                          ctr=0.3, position=8.4, opportunity=24, top_queries='سور القرآن للأطفال (500)')
        self.assertEqual(self.client.get('/admin/seo-opportunities/').status_code, 302)
        self.client.force_login(u)
        r = self.client.get('/admin/seo-opportunities/')
        self.assertContains(r, 'سور القرآن للأطفال')


class CtrOptimizerTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        from blog.models import Post
        u = get_user_model().objects.create_user('w', 'w@example.com', 'x')
        self.post = Post.objects.create(title='شرح سور الفيل إلى الناس للأطفال: قصص ومعاني وأنشطة', slug='fil-kids',
                                        author=u, content='x', status='published')
        from datetime import timedelta
        from django.utils import timezone
        Post.objects.filter(pk=self.post.pk).update(updated_at=timezone.now() - timedelta(days=60))

    def test_skips_recently_edited_post(self):
        from core import ctr_optimizer
        from blog.models import Post
        from django.utils import timezone
        Post.objects.filter(pk=self.post.pk).update(updated_at=timezone.now())
        self._perf(0.5, 8.2)
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None), 0)

    def test_skips_redirected_page(self):
        from core import ctr_optimizer
        from core.models import GscPagePerformance
        self._perf(0.5, 8.2)
        GscPagePerformance.objects.update(page_status='redirect')
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None), 0)

    def _perf(self, ctr, pos, impr=800):
        from core.models import GscPagePerformance
        GscPagePerformance.objects.update_or_create(url='https://alagme.com/blog/fil-kids/', defaults=dict(
            impressions=impr, clicks=int(impr * ctr / 100), ctr=ctr, position=pos, opportunity=20,
            top_queries='سورة قريش للاطفال (400)، الفيل (100)'))

    def test_starts_then_reverts_when_not_better(self):
        from datetime import timedelta
        from django.utils import timezone
        from core import ctr_optimizer
        from core.models import SerpTitleTest
        self._perf(0.5, 8.2)
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None), 1)
        self.post.refresh_from_db()
        self.assertTrue(self.post.serp_title.startswith('سورة قريش للأطفال'))
        self.assertEqual(self.client.get('/blog/fil-kids/').status_code, 200)
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None), 0)  # مفيش تجربة تانية لنفس الصفحة
        SerpTitleTest.objects.update(started_at=timezone.now() - timedelta(days=29))
        self._perf(0.5, 8.2)
        ctr_optimizer.evaluate(write=lambda *_: None)
        self.post.refresh_from_db()
        self.assertEqual(self.post.serp_title, '')
        self.assertEqual(SerpTitleTest.objects.get().status, 'reverted')

    def test_keeps_when_better(self):
        from datetime import timedelta
        from django.utils import timezone
        from core import ctr_optimizer
        from core.models import SerpTitleTest
        self._perf(0.5, 8.2)
        ctr_optimizer.start_tests(write=lambda *_: None)
        SerpTitleTest.objects.update(started_at=timezone.now() - timedelta(days=29))
        self._perf(3.5, 8.0)
        ctr_optimizer.evaluate(write=lambda *_: None)
        self.post.refresh_from_db()
        self.assertTrue(self.post.serp_title)
        self.assertEqual(SerpTitleTest.objects.get().status, 'kept')

    def test_evaluate_matches_encoded_arabic_url(self):
        from datetime import timedelta
        from urllib.parse import quote
        from django.utils import timezone
        from blog.models import Post
        from core import ctr_optimizer
        from core.models import GscPagePerformance, SerpTitleTest
        p = Post.objects.create(title='عنوان', slug='مقال-عربي', author=self.post.author, content='x',
                                status='published', serp_title='جديد')
        SerpTitleTest.objects.create(post=p, query='q', old_title='عنوان', new_title='جديد', base_impressions=500,
                                     base_ctr=0.5, base_position=8, started_at=timezone.now() - timedelta(days=29))
        GscPagePerformance.objects.create(url=f"https://alagme.com/blog/{quote('مقال-عربي')}/", impressions=500,
                                          clicks=20, ctr=4.0, position=8, opportunity=1, top_queries='')
        self.assertEqual(ctr_optimizer.evaluate(write=lambda *_: None), 1)
        self.assertEqual(SerpTitleTest.objects.get(post=p).status, 'kept')

    def test_evaluates_after_15_days_with_daily_data_only(self):
        from datetime import timedelta
        from django.utils import timezone
        from core import ctr_optimizer
        from core.models import SerpTitleTest
        self._perf(0.5, 8.2)
        ctr_optimizer.start_tests(write=lambda *_: None)
        started = timezone.now() - timedelta(days=16)
        SerpTitleTest.objects.update(started_at=started)
        day = ctr_optimizer._la_date(started)
        before, after = str(day), str(day + timedelta(days=2))
        rows = [('https://alagme.com/blog/fil-kids/', before, 0, 400, 8.0),    # قبل التغيير: يتجاهل
                ('https://alagme.com/blog/fil-kids/', after, 30, 500, 8.0)]    # بعده: 6%
        self.assertEqual(ctr_optimizer.evaluate(write=lambda *_: None, fetch=lambda a, b: rows), 1)
        t = SerpTitleTest.objects.get()
        self.assertEqual(t.status, 'kept')
        self.assertEqual(t.result_ctr, 6.0)

    def test_without_daily_data_waits_28_days(self):
        from datetime import timedelta
        from django.utils import timezone
        from core import ctr_optimizer
        from core.models import SerpTitleTest
        self._perf(0.5, 8.2)
        ctr_optimizer.start_tests(write=lambda *_: None)
        SerpTitleTest.objects.update(started_at=timezone.now() - timedelta(days=16))
        self.assertEqual(ctr_optimizer.evaluate(write=lambda *_: None), 0)
        self.assertEqual(SerpTitleTest.objects.get().status, 'active')

    def test_reverted_page_gets_another_query_after_28_days(self):
        from datetime import timedelta
        from django.utils import timezone
        from core import ctr_optimizer
        from core.models import SerpTitleTest
        self._perf(0.5, 8.2)
        from core.models import GscPagePerformance
        GscPagePerformance.objects.update(top_queries='سورة قريش للاطفال (400)، تفسير سورة الفيل للاطفال (100)')
        ctr_optimizer.start_tests(write=lambda *_: None)
        t = SerpTitleTest.objects.get()
        t.status, t.decided_at = 'reverted', timezone.now() - timedelta(days=30)
        t.started_at = timezone.now() - timedelta(days=46)
        t.save()
        self.post.serp_title = ''
        self.post.save(update_fields=['serp_title'])
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None), 1)
        self.assertEqual(SerpTitleTest.objects.count(), 2)
        self.assertNotEqual(SerpTitleTest.objects.first().query, t.query)

    def test_daily_limit_is_100(self):
        from core import ctr_optimizer
        self.assertEqual(ctr_optimizer.MAX_NEW_PER_DAY, 100)
        self.assertEqual(ctr_optimizer.TEST_DAYS, 15)

    def test_skips_good_ctr_and_brand(self):
        from core import ctr_optimizer
        self._perf(5.0, 8.0)
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None), 0)
        self.assertFalse(ctr_optimizer.usable_query('مؤسسة العجمي للقرآن', 'عنوان'))


class CrossLinksTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        from blog.models import Post
        from core import crosslinks
        from qna.models import PublicQuestion
        crosslinks._MEMO.clear()
        u = get_user_model().objects.create_user('xl', 'xl@example.com', 'x')
        self.post = Post.objects.create(title='زقزوق البرتقالي والفستقي: شرح كامل', slug='zaqzuq-guide',
                                        author=u, content='كلام تجريبي عن الموضوع. ' * 400, status='published', keywords='زقزوق, فستقي')
        from django.core.cache import cache
        cache.clear()
        self.q = PublicQuestion.objects.create(visitor_name='زائر', title='ما معنى زقزوق البرتقالي والفستقي؟',
                                               question_text='سؤال تجريبي طويل بما يكفي للاختبار', status='approved')

    def tearDown(self):
        from core import crosslinks
        crosslinks._MEMO.clear()

    def test_links_both_ways(self):
        from core.crosslinks import posts_for_question, questions_for_post
        self.assertIn('zaqzuq-guide', [s for s, _ in posts_for_question(self.q)])
        self.assertIn(self.q.slug, [s for s, _ in questions_for_post(self.post)])
        r = self.client.get('/blog/zaqzuq-guide/')
        self.assertContains(r, 'أسئلة الزوار عن الموضوع')


class GeoPricingTests(TestCase):
    """اختيار صفحة البلد مستقل عن عملة عرض السعر الداخلي"""
    UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Safari/604.1'

    def get(self, path, country, ua=None):
        from unittest import mock
        with mock.patch('core.geo._lookup', return_value=country):
            return self.client.get(path, HTTP_USER_AGENT=ua or self.UA, HTTP_X_FORWARDED_FOR='1.2.3.4')

    def test_packages_page_is_the_same_for_every_country(self):
        # الأسعار اتشالت، فصفحة الباقات مابقتش بتحوّل الزائر لصفحة بلده
        for country in ('EG', 'SA', 'JO', 'US'):
            r = self.get('/pricing/', country)
            self.assertEqual(r.status_code, 200, country)
            self.assertContains(r, 'pk-card')
        self.assertEqual(self.get('/en/pricing/', 'GB').status_code, 200)

    def test_country_choice_is_independent_of_location(self):
        self.assertContains(self.get('/online-quran/egypt/', 'SA'), 'تحفيظ القرآن الكريم أونلاين في مصر')
        self.assertContains(self.get('/online-quran/saudi-arabia/', 'EG'), 'في السعودية')
        self.assertContains(self.get('/en/online-quran-classes/uk/', 'US'), '<h1>Online Quran Classes in UK</h1>')

    def test_booking_saves_the_visitors_country_price(self):
        from unittest import mock
        from accounts.models import TrialBooking
        with mock.patch('core.geo._lookup', return_value='SA'):
            r = self.client.post(reverse('booking_start'), {'name': 'أم يوسف', 'phone': '+966511111111'},
                                 HTTP_USER_AGENT=self.UA, HTTP_X_FORWARDED_FOR='1.2.3.4')
        self.assertEqual(r.status_code, 200)
        b = TrialBooking.objects.get(phone='+966511111111')
        self.assertEqual((b.price_currency, b.price_quote), ('SAR', 'ريال سعودي: الحصة 15 · 4 حصص 60 · 8 حصص 120 · 12 حصة 180'))
        # كمّل الحجز من بلد تاني (VPN مثلًا): بيفضل بسعر أول خطوة
        with mock.patch('core.geo._lookup', return_value='EG'):
            self.client.post(reverse('contact'), {'name': 'أم يوسف', 'phone': '+966511111111', 'country': 'السعودية',
                                                  'gender': 'male', 'booking_token': r.json()['token']},
                             HTTP_USER_AGENT=self.UA, HTTP_X_FORWARDED_FOR='1.2.3.4')
        b.refresh_from_db()
        self.assertTrue(b.is_complete)
        self.assertEqual(b.price_currency, 'SAR')
        with mock.patch('core.geo._lookup', return_value='EG'):
            self.client.post(reverse('booking_start'), {'name': 'أم علي', 'phone': '+201000000001'},
                             HTTP_USER_AGENT=self.UA, HTTP_X_FORWARDED_FOR='1.2.3.4')
        self.assertTrue(TrialBooking.objects.get(phone='+201000000001').price_quote.startswith('جنيه مصري: الحصة 50 · 4 حصص 200'))

    def test_jordan_oman_bahrain_local_currency(self):
        from core.pricing import package_price
        self.assertEqual(package_price('JOD', 4), 12)       # 4 دولار = 2.8 دينار -> 3 للحصة
        self.assertEqual(package_price('KWD', 4), 4)
        self.assertEqual(self.get('/online-quran/egypt/', 'OM').status_code, 200)
        r = self.get('/online-quran/bahrain/', 'BH')
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'دينار بحريني')

    def test_bots_are_not_redirected(self):
        googlebot = 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'
        r = self.get('/online-quran/egypt/', 'US', ua=googlebot)
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, '>200<')
        self.assertEqual(self.get('/pricing/', 'US', ua=googlebot).status_code, 200)

    def test_real_lookup(self):
        from core.geo import _lookup
        self.assertEqual(_lookup('8.8.8.8'), 'US')
        self.assertEqual(_lookup('127.0.0.1'), '')


class RamadanAndChallengeTests(TestCase):
    """رمضان وتحدي جزء عمّ: النسخ الإنجليزي، الربط بين اللغتين، وشريط رمضان التلقائي"""

    def test_english_pages(self):
        for path in ['/en/quran/juz-amma-challenge/', '/en/quran/certificate/', '/en/ramadan/']:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, path)
            self.assertContains(r, 'hreflang="ar"')
        r = self.client.get('/en/quran/juz-amma-challenge/')
        self.assertContains(r, 'Surah An-Nas')
        self.assertContains(r, 'Start on 1 Ramadan')
        self.assertContains(r, "dir:'ltr'")

    def test_arabic_pages_link_english(self):
        for path, alt in [('/quran/juz-amma-challenge/', '/en/quran/juz-amma-challenge/'),
                          ('/quran/certificate/', '/en/quran/certificate/'), ('/ramadan/', '/en/ramadan/')]:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, path)
            self.assertContains(r, alt)
        r = self.client.get('/quran/juz-amma-challenge/')
        self.assertContains(r, 'ابدأ مع أول رمضان')
        self.assertContains(r, "dir:'rtl'")
        self.assertContains(self.client.get('/ramadan/'), 'جدول رمضان للطفل')

    def test_ramadan_banner_window(self):
        from datetime import date
        from unittest import mock
        with mock.patch('django.utils.timezone.localdate', return_value=date(2027, 2, 1)):
            r = self.client.get('/about/')
            self.assertContains(r, 'باقي 7 أيام على رمضان')
            self.assertNotContains(self.client.get('/ramadan/'), 'season-bar')
            self.assertContains(self.client.get('/en/'), 'days to Ramadan')
        with mock.patch('django.utils.timezone.localdate', return_value=date(2026, 12, 1)):
            self.assertNotContains(self.client.get('/about/'), 'season-bar')


class DuplicateContentTests(TestCase):
    """الصفحات الجاهزة وصفحات الدول: كل صفحة لها محتوى خاص، والنسخ المطابقة للرئيسية بتتحول لها"""

    def test_presets_same_as_hub_redirect(self):
        for old, new in [('/quran/khatma/30-days/', '/quran/khatma/'), ('/en/quran/khatam-planner/30-days/', '/en/quran/khatam-planner/'),
                         ('/quran/hifz-plan/3-years/', '/quran/hifz-plan/'), ('/en/quran/memorization-planner/3-years/', '/en/quran/memorization-planner/')]:
            r = self.client.get(old)
            self.assertEqual(r.status_code, 301, old)
            self.assertEqual(r['Location'], new)
        from learning.views_planner import all_urls
        self.assertNotIn('/quran/khatma/30-days/', all_urls())

    def test_each_preset_has_unique_section(self):
        from learning import planner as P
        from learning.planner_unique import HIFZ_AR, HIFZ_EN, KHATMA_AR, KHATMA_EN
        for slug in P.KHATMA_PRESETS:
            if slug == '30-days':
                continue
            self.assertIn(slug, KHATMA_AR)
            self.assertIn(slug, KHATMA_EN)
        for y in (1, 2, 4, 5):
            self.assertIn(y, HIFZ_AR)
            self.assertIn(y, HIFZ_EN)
        r = self.client.get('/quran/khatma/7-days/')
        self.assertContains(r, 'فمي بشوق')
        self.assertNotContains(r, 'كيف تستخدم حاسبة الختمة')
        self.assertContains(self.client.get('/quran/khatma/'), 'كيف تستخدم حاسبة الختمة')
        self.assertContains(self.client.get('/quran/khatma/ramadan/'), 'pl-prayers')

    def test_country_guides(self):
        from core.countries import COUNTRIES, EN
        from core.country_guides import AR as GA, EN as GE
        for c in COUNTRIES:
            self.assertIn(c['slug'], GA)
        for s in EN:
            self.assertIn(s, GE)
        self.assertContains(self.client.get('/online-quran/germany/'), 'id="guide"')
        self.assertContains(self.client.get('/en/online-quran-classes/uk/'), 'id="guide"')


class LegacyConsolidationTests(TestCase):
    """مقالات قديمة متكررة: تتحول 301 للمقال الأشمل، و/qna/ القديم يروح للأسئلة"""

    def test_legacy_slugs_in_redirect_map(self):
        m = merged_redirects()
        self.assertEqual(m.get('تعلم-التجويد'), 'learn-tajweed-roadmap')
        self.assertEqual(m.get('madd-elongation-in-the-quran-its-types-examples-an'), 'madd-rules-tajweed-english')

    def test_draft_legacy_post_redirects(self):
        u = get_user_model().objects.create_user('lg', 'lg@example.com', 'x')
        Post.objects.create(title='قديم', slug='تعلم-التجويد', author=u, content='x', status='draft')
        r = self.client.get('/blog/تعلم-التجويد/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], '/blog/learn-tajweed-roadmap/')

    def test_migration_drafts_legacy_posts(self):
        import importlib
        from django.apps import apps
        u = get_user_model().objects.create_user('lg2', 'lg2@example.com', 'x')
        Post.objects.create(title='قديم', slug='تعلم-التجويد', author=u, content='x', status='published')
        importlib.import_module('blog.migrations.0159_draft_legacy_duplicates').run(apps, None)
        self.assertEqual(Post.objects.get(slug='تعلم-التجويد').status, 'draft')
        self.assertEqual(self.client.get('/blog/تعلم-التجويد/').status_code, 301)

    def test_qna_redirect(self):
        r = self.client.get('/qna/')
        self.assertEqual((r.status_code, r['Location']), (301, '/questions/'))


class SitemapNotNoindexedTests(TestCase):
    """أي صفحة في السايت ماب لازم ماتاخدش X-Robots-Tag: noindex (صفحات الدول والبرامج ورمضان كانت بتاخده)"""

    def test_every_sitemap_path_is_public(self):
        from urllib.parse import urlparse
        from config.middleware import is_public_path
        idx = self.client.get('/sitemap.xml').content.decode()
        paths = []
        for loc in re.findall(r'<loc>([^<]+)</loc>', idx):
            p = urlparse(loc).path
            if p.endswith('.xml'):
                paths += [urlparse(x).path for x in re.findall(r'<loc>([^<]+)</loc>', self.client.get(p).content.decode())]
            else:
                paths.append(p)
        self.assertGreater(len(paths), 20)
        self.assertEqual([p for p in paths if not is_public_path(p)], [])

    def test_country_and_ramadan_pages_have_no_noindex_header(self):
        for url in ('/ramadan/', '/level-test/', '/online-quran/'):
            self.assertNotIn('X-Robots-Tag', self.client.get(url))


class RankingPagesTests(TestCase):
    """صفحات عليها ظهور كبير في جوجل: مقالات كاملة بدل أقسام مدمجة، والأسئلة اللي ليها مقال بتتحول له"""

    def test_restored_articles_not_merged(self):
        m = merged_redirects()
        for slug in ('madd-farq-and-tamkin', 'tafsir-ayah-rabbi-inni-lima-anzalta-ilayya-faqir',
                     'ha-al-kinaya-rules', 'idgham-mutajanisayn'):
            self.assertNotIn(slug, m)
        self.assertEqual(m['ghunnah-levels'], 'ghunnah-five-levels')

    def test_question_with_article_redirects(self):
        import json
        from pathlib import Path
        from content_seed import load_articles
        m = json.loads((Path(__file__).resolve().parents[1] / 'content_seed' / 'question_redirects.json').read_text())
        slugs = {a['slug'] for a in load_articles()}
        for target in m.values():
            self.assertIn(target.split('#')[0], slugs)
        u = get_user_model().objects.create_user('qr', 'qr@example.com', 'x')
        cat = QuestionCategory.objects.create(name='تجويد', slug='tajweed-q')
        PublicQuestion.objects.create(title='ما معنى حروف الاستعلاء والاستفال؟', slug='ما-معنى-حروف-الاستعلاء-والاستفال',
                                      question_text='x', category=cat, status='approved')
        r = self.client.get('/questions/question/ما-معنى-حروف-الاستعلاء-والاستفال/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], '/blog/istila-and-istifal-letters/')


class GscPerformanceAdminTests(TestCase):
    """جدول أداء جوجل: حالة كل صفحة، والروابط بالعربي، واللقطات الأسبوعية للمقارنة"""

    def setUp(self):
        from core.models import GscPagePerformance
        u = get_user_model().objects.create_user('g', 'g@example.com', 'x')
        Post.objects.create(title='مقال', slug='live-post', author=u, content='كلام ' * 400, status='published')
        Post.objects.create(title='قديم', slug='تعلم-التجويد', author=u, content='x', status='draft')
        for url in ('https://alagme.com/blog/live-post/',
                    'https://alagme.com/blog/%D8%AA%D8%B9%D9%84%D9%85-%D8%A7%D9%84%D8%AA%D8%AC%D9%88%D9%8A%D8%AF/',
                    'https://alagme.com/questions/question/x-y/', 'https://alagme.com/blog/no-such-post/'):
            GscPagePerformance.objects.create(url=url, impressions=500, clicks=2, ctr=0.4, position=9,
                                              opportunity=10, top_queries='q (100)')

    def test_statuses(self):
        from core.gsc_status import refresh_statuses
        from core.models import GscPagePerformance
        refresh_statuses()
        st = dict(GscPagePerformance.objects.values_list('url', 'page_status'))
        self.assertEqual(st['https://alagme.com/blog/live-post/'], 'live')
        self.assertEqual(st['https://alagme.com/blog/%D8%AA%D8%B9%D9%84%D9%85-%D8%A7%D9%84%D8%AA%D8%AC%D9%88%D9%8A%D8%AF/'], 'redirect')
        self.assertEqual(st['https://alagme.com/questions/question/x-y/'], 'noindex')
        self.assertEqual(st['https://alagme.com/blog/no-such-post/'], 'missing')

    def test_weekly_snapshot_once(self):
        from core.gsc_status import take_snapshot
        self.assertEqual(take_snapshot(), 4)
        self.assertEqual(take_snapshot(), 0)

    def test_admin_shows_live_only_by_default_and_decoded(self):
        admin_user = get_user_model().objects.create_superuser('adm', 'adm@example.com', 'x')
        self.client.force_login(admin_user)
        r = self.client.get('/admin/core/gscpageperformance/')
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('/blog/live-post/', html)
        self.assertNotIn('/blog/تعلم-التجويد/', html)
        r = self.client.get('/admin/core/gscpageperformance/?st=all')
        self.assertIn('/blog/تعلم-التجويد/', r.content.decode())
        self.assertEqual(self.client.get('/admin/seo-opportunities/').status_code, 200)


class BookingQualityTests(TestCase):
    """حجز مكرر من نفس الرقم، وتوحيد اسم الدولة، وعدد الحجوزات لكل صفحة في جدول جوجل"""

    def _book(self, phone='+966 50 000 0001', country='المملكة العربية السعودية', notes=''):
        import json
        first = json.dumps({'l': '/blog/al-muawwidhat-meaning-and-virtues/', 'r': 'https://www.google.com/', 'u': '', 'c': ''})
        return self.client.post(reverse('contact'), {'name': 'أم علي', 'phone': phone, 'country': country,
                                                     'gender': 'female', 'notes': notes, 'trk_first': first,
                                                     'trk_prev': '/blog/al-muawwidhat-meaning-and-virtues/'})

    def test_resubmit_same_phone_updates_instead_of_duplicate(self):
        from unittest import mock
        from accounts.models import TrialBooking
        with mock.patch('accounts.booking_alerts.notify_new') as notify:
            self.assertEqual(self._book().status_code, 302)
            self._book(phone='00966500000001', notes='الولد عنده 7 سنين')
            self._book()
            self.assertEqual(notify.call_count, 1)
        self.assertEqual(TrialBooking.objects.count(), 1)
        b = TrialBooking.objects.get()
        self.assertEqual(b.country, 'السعودية')
        self.assertIn('7 سنين', b.notes)
        self.assertEqual(b.source, 'google')
        # الخطوة الأولى بعد حجز مكتمل متعملش حجز ناقص جديد
        r = self.client.post(reverse('booking_start'), {'name': 'أم علي', 'phone': '+966500000001'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(TrialBooking.objects.count(), 1)

    def test_other_phone_is_new_booking(self):
        from accounts.models import TrialBooking
        self._book()
        self._book(phone='+201000000002', country='Egypt')
        self.assertEqual(TrialBooking.objects.count(), 2)
        self.assertEqual(TrialBooking.objects.get(phone='+201000000002').country, 'مصر')

    def test_country_normalizer(self):
        from accounts.countries import normalize_country as n
        self.assertEqual(n('السعوديه'), 'السعودية')
        self.assertEqual(n('Great Britain'), 'بريطانيا')
        self.assertEqual(n(' KSA '), 'السعودية')
        self.assertEqual(n('جزر القمر'), 'جزر القمر')

    def test_bookings_by_path(self):
        from core import gsc_status
        gsc_status._BOOKINGS['at'] = None
        self._book()
        self._book(phone='+201000000003', country='مصر')
        self.assertEqual(gsc_status.bookings_by_path()['/blog/al-muawwidhat-meaning-and-virtues/'], 2)
        gsc_status._BOOKINGS['at'] = None


from django.test import override_settings as _ovr

_SLOTS = {'display': '5055786369', 'in_article': '5825621754', 'in_feed': '6177296341'}


@_ovr(ADSENSE_SLOTS=_SLOTS)
class AdUnitTests(TestCase):
    """وحدة إعلان أدسنس (alagme): جوه المقالات الطويلة وفي القوايم، ومش في صفحة الحجز"""

    def test_in_article_ad_placed_before_second_h2_and_not_next_to_cta(self):
        from core.templatetags.content_tags import in_article_ad
        slot = 'data-ad-slot="5825621754"'
        html = ''.join(f'<h2>t{i}</h2><p>{"x" * 50}</p>' for i in range(5))
        out = str(in_article_ad(html))
        self.assertEqual(out.count(slot), 1)
        self.assertLess(out.index('<h2>t0'), out.index(slot))
        self.assertLess(out.index(slot), out.index('<h2>t1'))
        with_cta = html.replace('<h2>t1', '<aside data-cta="mid"></aside><h2>t1')
        out = str(in_article_ad(with_cta))
        self.assertLess(out.index('<h2>t1'), out.index(slot))  # مش لازق في دعوة الحجز اللي قبل t1
        self.assertEqual(str(in_article_ad('<h2>a</h2><p>b</p>')), '<h2>a</h2><p>b</p>')
        # أقل إعلانات: وحدة واحدة حتى في المقال اللي فيه عناوين كتير، واتنين بس في المقال الطويل جدًا
        long = ''.join(f'<h2>t{i}</h2><p>{"x" * 50}</p>' for i in range(12))
        out = str(in_article_ad(long))
        self.assertEqual(out.count(slot), 1)
        self.assertLess(out.index(slot), out.index('<h2>t1'))
        words = lambda n: ' '.join(['كلمة'] * n)
        mid = ''.join(f'<h2>t{i}</h2><p>{words(150)}</p>' for i in range(12))   # 1800 كلمة
        self.assertEqual(str(in_article_ad(mid)).count(slot), 1)
        big = ''.join(f'<h2>t{i}</h2><p>{words(200)}</p>' for i in range(12))   # 2400 كلمة
        out = str(in_article_ad(big))
        self.assertEqual(out.count(slot), 2)
        self.assertLess(out.index('<h2>t2'), out.index(slot))
        self.assertLess(out.index('<h2>t7'), out.rindex(slot))

    def test_inline_ads_keep_nested_blocks_intact(self):
        from core.templatetags.content_tags import in_article_ad
        for tag in ('blockquote', 'li', 'td'):
            nested = f'<{tag}><p>{"x" * 100}</p><p>{"y" * 100}</p></{tag}>'
            if tag == 'li':
                nested = f'<ul>{nested}</ul>'
            elif tag == 'td':
                nested = f'<table><tr>{nested}</tr></table>'
            for mode in ('article', 'answer'):
                with self.subTest(tag=tag, mode=mode):
                    out = in_article_ad(f'<p>Intro</p><p>Text</p>{nested}<p>End</p>', mode)
                    self.assertIn(nested, out)
                    self.assertEqual(out.count('data-ad-slot="5825621754"'), 1)

    def test_display_ad_uses_column_width(self):
        # وحدة العرض بقت البانر اللي تحت العنوان (مقاسات ثابتة جوه عرض الصفحة)، ونص الصفحة فاضل «داخل المقال»
        html = self.client.get(reverse('qna:topic_hub', args=['hifz'])).content.decode()
        self.assertEqual(html.count('data-ad-slot="5055786369"'), 1)
        self.assertIn('class="ad-slot ad-top"', html)
        self.assertNotIn('data-full-width-responsive="true"', html)
        self.assertIn('data-ad-slot="5825621754"', html)

    def test_post_list_has_one_unit_only(self):
        u = get_user_model().objects.create_user('f2', 'f2@example.com', 'x')
        for i in range(12):
            Post.objects.create(title=f'مقال {i}', slug=f'list-{i}', author=u, content='كلام ' * 400, status='published')
        html = self.client.get('/blog/').content.decode()
        self.assertEqual(html.count('data-ad-slot="6177296341"'), 1)
        # ووحدة العرض بانر واحد تحت عنوان الصفحة، قبل القايمة
        self.assertEqual(html.count('data-ad-slot="5055786369"'), 1)
        self.assertLess(html.index('data-ad-slot="5055786369"'), html.index('class="posts"'))

    def test_article_has_no_extra_display_unit_after_text(self):
        u = get_user_model().objects.create_user('f3', 'f3@example.com', 'x')
        Post.objects.create(title='مقال طويل', slug='one-ad-post', author=u, status='published',
                            content=''.join(f'## عنوان {i}\n\n{"كلام مفيد عن القرآن والتجويد. " * 50}\n\n' for i in range(6)))
        html = self.client.get('/blog/one-ad-post/').content.decode()
        self.assertEqual(html.count('data-ad-slot="5825621754"'), 1)   # 1500 كلمة: وحدة واحدة جوه المقال
        # وحدة العرض مرة واحدة: بانر تحت العنوان قبل نص المقال، مش بعد النص
        self.assertEqual(html.count('data-ad-slot="5055786369"'), 1)
        self.assertLess(html.index('data-ad-slot="5055786369"'), html.index('class="article"'))

    def test_public_pages_without_ads_before_now_have_them(self):
        for path in ('/quran/tajweed/', '/quran/1/tajweed/', '/link-to-us/', '/en/link-to-us/'):
            self.assertContains(self.client.get(path), 'adsbygoogle.js', count=1, msg_prefix=path)

    def test_no_ads_on_booking_page(self):
        self.assertNotIn('data-ad-slot', self.client.get('/contact/').content.decode())


@_ovr(ADSENSE_SLOTS=_SLOTS)
class InFeedAdTests(TestCase):
    def test_in_feed_unit_after_four_questions(self):
        html = self.client.get(reverse('qna:question_list')).content.decode()
        slot = 'data-ad-slot="6177296341"'
        self.assertEqual(html.count(slot), 1)
        before, after = html.split(slot)
        self.assertEqual(before.count('class="qitem"'), 4)
        self.assertIn('class="qitem"', after)

    def test_in_feed_unit_inside_post_list(self):
        u = get_user_model().objects.create_user('f', 'f@example.com', 'x')
        for i in range(6):
            Post.objects.create(title=f'مقال {i}', slug=f'feed-{i}', author=u, content='كلام ' * 400, status='published')
        html = self.client.get('/blog/').content.decode()
        self.assertEqual(html.count('data-ad-slot="6177296341"'), 1)
        self.assertLess(html.index('class="posts"'), html.index('6177296341'))


class Batch2RankingPagesTests(TestCase):
    """الدفعة التانية: قصص الأطفال ومقالات التجويد رجعت مقالات كاملة، والأسئلة بتحوّل لمقالاتها"""

    def test_restored_not_merged_and_new_redirects(self):
        m = merged_redirects()
        for s in ('ashab-al-fil-story-for-kids', 'hud-story-for-kids', 'qarun-story-for-kids',
                  'tajweed-applied-surat-abasa', 'tajweed-applied-shura-opening'):
            self.assertNotIn(s, m)
        self.assertEqual(m['fatiha-explained-for-kids'], 'surat-al-fatiha-for-kids')

    def test_question_redirects_for_batch2(self):
        from qna.views import question_redirects
        q = question_redirects()
        self.assertEqual(q['لماذا-سمي-جزء-عم-بهذا-الاسم'], 'why-is-it-called-juz-amma')
        self.assertEqual(q['كيف-أقرأ-ماليه-هلك-في-سورة-الحاقة'], 'maliyah-halak')


class Batch3QuestionPagesTests(TestCase):
    """الدفعة التالتة: أسئلة ليها ظهور عالي بقت مقالات كاملة، و«أنواع المدود» عنوانه بيطابق البحث"""

    def test_question_redirects_for_batch3(self):
        from qna.views import question_redirects
        q = question_redirects()
        self.assertEqual(q['ما-السور-التي-تنتهي-كل-آياتها-بحرف-الراء'], 'surahs-ending-with-ra')
        self.assertEqual(q['ما-السور-التي-يستحب-قراءتها-يوم-الجمعة'], 'friday-surahs-sunnah')
        self.assertEqual(q['ما-الفرق-بين-الآية-والسورة'], 'ayah-vs-surah-difference')
        self.assertEqual(q['ما-معنى-أم-الكتاب-في-القرآن'], 'umm-al-kitab-meaning')

    def test_matched_questions_redirect_and_are_hidden_from_lists(self):
        from qna.models import PublicQuestion
        from qna.views import question_redirects
        q = question_redirects()
        self.assertEqual(q['من-أين-يبدأ-الجزء-الأول-من-القرآن-وما-أهم-موضوعاته'], 'juz-1-themes-and-summary')
        self.assertEqual(q['ما-الفرق-بين-رواية-حفص-ورواية-ورش'], 'hafs-and-warsh-differences')
        obj = PublicQuestion.objects.get(slug='ما-الفرق-بين-رواية-حفص-ورواية-ورش')
        r = self.client.get(f'/questions/question/{obj.slug}/')
        self.assertEqual(r.status_code, 301)
        self.assertIn('/blog/hafs-and-warsh-differences/', r['Location'])
        self.assertNotContains(self.client.get('/questions/'), obj.slug)

    def test_new_articles_seeded_and_madd_retitled(self):
        for s in ('surahs-ending-with-ra', 'friday-surahs-sunnah', 'ayah-vs-surah-difference',
                  'umm-al-kitab-meaning'):
            self.assertTrue(Post.objects.filter(slug=s, status='published').exists(), s)
        madd = Post.objects.get(slug='madd-types-tajweed')
        self.assertTrue(madd.title.startswith('أنواع المدود في التجويد مع الأمثلة'))
        self.assertIn('أنواع المدود مع الأمثلة في جدول واحد', madd.content)


    def test_fami_bishawq_restored(self):
        self.assertNotIn('tahzib-al-quran-fami-bishawq', merged_redirects())
        self.assertTrue(Post.objects.filter(slug='tahzib-al-quran-fami-bishawq', status='published').exists())
        self.assertIn('/blog/tahzib-al-quran-fami-bishawq/', Post.objects.get(slug='memory-science-and-hifz').content)



class ExpandedQuestionIndexingTests(TestCase):
    """الإجابة الموسعة (300+ كلمة) بتفتح صفحة السؤال لجوجل وتدخل السايت ماب، والقصيرة بتفضل noindex"""

    def test_expanded_answer_page_is_indexable_and_in_sitemap(self):
        from qna.models import PublicQuestion
        from urllib.parse import quote
        q = PublicQuestion.objects.select_related('official_answer').get(slug='كيف-أقرأ-هؤلاء-وكم-أمد-فيها')
        self.assertTrue(q.is_indexable)
        r = self.client.get(f'/questions/question/{q.slug}/')
        self.assertContains(r, '<meta name="robots" content="index, follow')
        sm = self.client.get('/sitemap.xml').content.decode()
        self.assertIn(quote(f'/questions/question/{q.slug}/'), sm)

    def test_short_answer_page_stays_noindex(self):
        short = _question_with_answer('راجع ما حفظته كل يوم.')
        r = self.client.get(f'/questions/question/{short.slug}/')
        self.assertContains(r, '<meta name="robots" content="noindex, follow">')


class GrowthStatsExportTests(TestCase):
    def test_export_is_noop_without_token_and_payload_is_encrypted(self):
        import os
        from core.growth_export import encrypt, export
        os.environ.pop('GROWTH_GITHUB_TOKEN', None)
        self.assertFalse(export())
        blob = encrypt({'pages': [{'path': '/blog/x/', 'queries': 'سر'}]})
        self.assertEqual(set(blob), {'v', 'key', 'nonce', 'data'})
        self.assertNotIn('blog', blob['data'])

    def test_stats_flag_articles_with_running_title_tests(self):
        from core.growth_export import build_stats
        from core.models import GscPagePerformance, SerpTitleTest
        u = get_user_model().objects.create_user('gs', 'gs@example.com', 'x')
        a = Post.objects.create(title='مقال أ', slug='gs-a', author=u, content='x', status='published')
        b = Post.objects.create(title='مقال ب', slug='gs-b', author=u, content='x', status='published')
        for slug, impr in (('gs-a', 500), ('gs-b', 400)):
            GscPagePerformance.objects.create(url=f'https://alagme.com/blog/{slug}/', impressions=impr, position=7,
                                              page_status='live')
        GscPagePerformance.objects.create(url='https://alagme.com/quran/2/255/', impressions=300, position=6)
        SerpTitleTest.objects.create(post=a, query='q', old_title='o', new_title='n')
        SerpTitleTest.objects.create(post=b, query='q', old_title='o', new_title='n', status=SerpTitleTest.REVERTED)
        pages = {p['path']: p for p in build_stats()['pages']}
        self.assertEqual(pages['/blog/gs-a/']['title_test'], 'active')
        self.assertEqual(pages['/blog/gs-b/']['title_test'], '')
        self.assertEqual(pages['/quran/2/255/']['title_test'], '')

    def test_stats_show_tests_and_overrides_of_any_page(self):
        from django.utils import timezone
        from core.growth_export import build_stats
        from core.models import GscPagePerformance, SerpOverride, SerpTitleTest
        GscPagePerformance.objects.create(url='https://alagme.com/adhkar/sleep/', impressions=450, position=8)
        GscPagePerformance.objects.create(url='https://alagme.com/quran/109/', impressions=900, position=9)
        SerpTitleTest.objects.create(path='/adhkar/sleep/', query='q', old_title='', new_title='جديد',
                                     status=SerpTitleTest.KEPT, decided_at=timezone.now())
        SerpTitleTest.objects.create(path='/quran/109/', query='q', old_title='', new_title='تجربة')
        SerpOverride.objects.create(path='/adhkar/sleep/', title='جديد', description='')
        pages = {p['path']: p for p in build_stats()['pages']}
        self.assertTrue(pages['/adhkar/sleep/']['title_test'].startswith('kept:2'))
        self.assertEqual(pages['/adhkar/sleep/']['serp_title'], 'جديد')
        self.assertEqual(pages['/quran/109/']['title_test'], 'active')


class ExpandExistingTests(TestCase):
    def test_article_ayat_have_listen_buttons(self):
        r = self.client.get('/blog/surahs-ending-with-ra/')
        self.assertContains(r, 'class="ayah-play" data-src="https://everyayah.com/data/Husary_128kbps/054001.mp3"')
        self.assertContains(r, 'js/ayah-audio')

    def test_surah_page_lists_questions_about_the_surah(self):
        r = self.client.get('/quran/18/')
        self.assertContains(r, 'أسئلة عن سورة الكهف')

    def test_videos_link_to_articles(self):
        from videos.models import Video
        v = Video.objects.get(slug='tajweed-class-noon-sakinah-recording')
        self.assertEqual(v.related_post.slug, 'noon-sakinah-tanween-rules')
        self.assertContains(self.client.get(f'/videos/{v.slug}/'), '/blog/noon-sakinah-tanween-rules/')

    def test_surah_page_links_merged_article_directly(self):
        r = self.client.get('/quran/100/')
        self.assertNotContains(r, 'href="/blog/juz-amma-plan-for-kids/"')
        self.assertContains(r, 'href="/blog/homeschool-quran-curriculum/#')

    def test_kids_corner_has_whatsapp_share(self):
        self.assertContains(self.client.get('/kids/'), 'id="kd-share"')


class AdsensePublisherTests(TestCase):
    """إعلانات الناشر داخل المقالات وصفحات AMP"""

    def test_inline_ad_only_in_long_official_answers(self):
        long_text = '\n\n'.join(f'## عنوان {i}\n\n{"راجع ما حفظته كل يوم. " * 20}' for i in range(4))
        question = _question_with_answer(long_text)
        html = self.client.get(question.get_absolute_url()).content.decode()
        slot = 'data-ad-slot="2968451133"'
        self.assertEqual(html.count(slot), 1)   # وحدة واحدة في نص الإجابة مهما طالت
        self.assertEqual(html.count('class="answer-continued"'), 1)
        self.assertLess(html.index('id="official-answer"'), html.index(slot))
        self.assertLess(html.index(slot), html.index('id="answers-section"'))
        self.assertEqual(html.count('data-ad-slot="8338579341"'), 1)
        self.assertEqual(html.count('adsbygoogle.js'), 1)
        QuestionAnswer.objects.filter(question=question).update(answer_text='راجع ما حفظته كل يوم.')
        short = self.client.get(question.get_absolute_url()).content.decode()
        self.assertNotIn(slot, short)
        self.assertEqual(short.count('data-ad-slot="8338579341"'), 1)

    @_ovr(ADSENSE_SLOTS={'display': '', 'in_article': '2968451133'})
    def test_topic_hub_spaces_units_between_complete_answers(self):
        html = self.client.get(reverse('qna:topic_hub', args=['hifz'])).content.decode()
        slot = 'data-ad-slot="2968451133"'
        parts = html.split(slot)
        self.assertEqual([part.count('</article>') for part in parts], [4, 10, 11])
        self.assertTrue(all('<article class="answer official"' in part for part in parts))

    def test_loader_uses_current_publisher_and_article_slot(self):
        u = get_user_model().objects.create_user('ad', 'ad@example.com', 'x')
        Post.objects.create(title='مقال', slug='ads-post', author=u, status='published',
                            content=''.join(f'## عنوان {i}\n\n{"كلام مفيد عن القرآن والتجويد. " * 60}\n\n' for i in range(6)))
        html = self.client.get('/blog/ads-post/').content.decode()
        self.assertIn('client=ca-pub-4253419170065458', html)
        self.assertNotIn('2002969531438023', html)  # الحساب الفردي اللي اترفض
        # علامة ربط الموقع بالحساب في كل الصفحات (حتى اللي من غير إعلانات)
        self.assertIn('<meta name="google-adsense-account" content="ca-pub-4253419170065458">', html)
        self.assertContains(self.client.get('/quran/36/'), '<meta name="google-adsense-account" content="ca-pub-4253419170065458">')
        self.assertEqual(html.count('adsbygoogle.js'), 1)
        self.assertIn('data-ad-slot="2968451133"', html)
        self.assertIn('rel="amphtml"', html)
        amp = self.client.get('/blog/ads-post/amp/').content.decode()
        self.assertIn('rel="canonical" href="https://alagme.com/blog/ads-post/"', amp)
        self.assertEqual(amp.count('custom-element="amp-auto-ads"'), 1)
        self.assertIn('<body>\n  <amp-auto-ads type="adsense" data-ad-client="ca-pub-4253419170065458">', amp)
        self.assertNotIn('adsbygoogle.js', amp)
        self.assertEqual(amp.count('custom-element="amp-ad"'), 1)
        self.assertEqual(amp.count('data-ad-slot="8338579341"'), 1)
        self.assertIn('data-auto-format="mcrspv"', amp)
        self.assertEqual(html.count('data-ad-slot="8338579341"'), 1)

    def test_ad_placement_without_headings(self):
        from core.templatetags.content_tags import in_article_ad
        body = str(in_article_ad('<p>Introduction</p><p>Explanation</p>'))
        self.assertLess(body.index('Introduction'), body.index('2968451133'))
        self.assertLess(body.index('2968451133'), body.index('Explanation'))

    def test_public_auto_ads(self):
        for path in ('/en/pricing/', '/fr/', '/quran/hifz-plan/', '/programs/nourania/', '/tajweed-course/'):
            self.assertContains(self.client.get(path), 'adsbygoogle.js', count=1, msg_prefix=path)

    def test_reading_and_quiz_pages_use_manual_ads_only(self):
        """أذكار وكويز الأطفال: وحدة يدوية ومالتي-بليكس بعد المحتوى، ومن غير ?client= (يعني بلا إعلانات تلقائية جوه النص)"""
        from learning import adhkar
        slug = adhkar.SLUG_ORDER[0]
        for path in (f'/adhkar/{slug}/', '/kids/surahs/', '/kids/adab/', '/kids/adhkar/'):
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, path)
            html = r.content.decode()
            self.assertEqual(html.count('adsbygoogle.js'), 1, path)
            self.assertNotIn('adsbygoogle.js?client=', html, path)
            self.assertNotIn('class="with-ads"', html, path)
            self.assertEqual(html.count('data-ad-slot="2968451133"'), 1, path)
            self.assertEqual(html.count('data-ad-slot="8338579341"'), 1, path)
            self.assertLess(html.index('data-ad-slot="2968451133"'), html.index('data-ad-slot="8338579341"'), path)
        # وصفحة محتوى عادية لسه فيها الإعلانات التلقائية
        self.assertContains(self.client.get('/tajweed-course/'), 'adsbygoogle.js?client=', count=1)


@override_settings(**TEST_SETTINGS)
class FreeToolsShowcaseTests(TestCase):
    """الأدوات المجانية ظاهرة في كل الموقع: قائمة الهيدر، الرئيسية، صفحة الأدوات، شريط «جديد»، وصفحات الأسئلة"""

    def test_registry_links_resolve(self):
        from datetime import date

        from core import free_tools as ft
        for lang in ('ar', 'en'):
            items = ft.tools(lang, today=date(2026, 12, 1))
            self.assertEqual(len({t['key'] for t in items}), len(items))
            for t in items:
                self.assertTrue(t['href'].startswith('/en/' if lang == 'en' else '/'), t)
                self.assertEqual(self.client.get(t['href']).status_code, 200, t['href'])
            for key in ft.FEATURED[lang] + ft.NAV[lang]:
                self.assertIn(key, {t['key'] for t in items})
        # المسابقة بتختفي من القوايم بعد رمضان
        self.assertIn('contest', [t['key'] for t in ft.tools('ar', today=date(2027, 3, 1))])
        self.assertNotIn('contest', [t['key'] for t in ft.tools('ar', today=date(2027, 3, 20))])

    def test_promo_rotates_and_skips_own_page(self):
        from datetime import date, timedelta

        from core import free_tools as ft
        day = date(2026, 12, 1)
        seen = {ft.promo_for('/blog/', 'ar', day + timedelta(days=i))['key'] for i in range(10)}
        self.assertEqual(seen, {'course', 'courses', 'tasmee', 'kids', 'quiz', 'qbank', 'halaqa'})
        for i in range(6):
            self.assertNotEqual(ft.promo_for('/tajweed-course/day-3/', 'ar', day + timedelta(days=i))['key'], 'course')
            self.assertIn(ft.promo_for('/en/blog/x/', 'en', day + timedelta(days=i))['key'], {'course', 'alphabet', 'tasmee', 'kids', 'quiz', 'qbank'})
        for path in ('/dashboard/', '/teacher-portal/x/', '/contact/', '/jobs/quran-teacher/'):
            self.assertIsNone(ft.promo_for(path, 'ar', day))

    def test_header_menu_on_every_page(self):
        for url, lang_all in (('/', 'كل الأدوات المجانية'), ('/blog/', 'كل الأدوات المجانية'), ('/en/', 'All free tools')):
            r = self.client.get(url)
            self.assertContains(r, 'class="nav-drop"')
            self.assertContains(r, 'href="/tajweed-course/"' if not url.startswith('/en/') else 'href="/en/tajweed-course/"')
            self.assertContains(r, lang_all)
        r = self.client.get('/')
        self.assertContains(r, 'href="/quran/tasmee/"')
        self.assertContains(r, 'href="/kids/"')
        self.assertContains(r, 'href="/quran/"')  # المصحف جوه القائمة

    def test_home_showcase_and_hub_pages(self):
        r = self.client.get('/')
        self.assertContains(r, 'id="tools-title"')
        self.assertContains(r, 'class="tool-card"', count=6)
        self.assertContains(self.client.get('/en/'), 'class="tool-card"', count=6)
        r = self.client.get('/free-tools/')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, 'hreflang="en" href="https://alagme.com/en/free-tools/"')
        self.assertContains(r, 'href="/kids/"')
        r = self.client.get('/en/free-tools/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'href="/en/quran/memorization-test/"')
        sitemap = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('https://alagme.com/free-tools/</loc>', sitemap)
        self.assertIn('https://alagme.com/en/free-tools/</loc>', sitemap)

    def test_promo_bar_and_question_aside(self):
        # من أول شعبان شريط رمضان بياخد مكان شريط «جديد»
        html = self.client.get('/blog/').content.decode()
        self.assertTrue('class="promo-bar"' in html or 'class="season-bar"' in html)
        self.assertNotContains(self.client.get('/contact/'), 'class="promo-bar"')
        q = PublicQuestion.objects.first()
        if q:
            r = self.client.get(reverse('qna:question_detail', args=[q.slug]))
            if r.status_code == 200:
                self.assertContains(r, 'class="tool-grid compact"')


class WeeklyContent20261204Tests(TestCase):
    def test_new_articles_published(self):
        from blog.models import Post
        for slug in ('daf-surat-ar-rum-hafs', 'nabi-and-rasul-difference'):
            p = Post.objects.get(slug=slug)
            self.assertEqual(p.status, 'published', slug)
            r = self.client.get(f'/blog/{slug}/')
            self.assertEqual(r.status_code, 200, slug)
        self.assertContains(self.client.get('/blog/izhar-yasin-nun-hafs/'), '/blog/daf-surat-ar-rum-hafs/')
        self.assertContains(self.client.get('/blog/tafsir-ayah-khatam-an-nabiyyin/'), '/blog/nabi-and-rasul-difference/')


class FrenchPagesTests(TestCase):
    """النسخة الفرنساوي (/fr/): الصفحات شغالة LTR، hreflang بين اللغات التلاتة، السايت ماب، والحجز بيتعلّم [FR site]"""

    def test_pages_and_hreflang(self):
        pairs = {'/fr/': ('/', '/en/'), '/fr/programmes/': ('/pricing/', '/en/pricing/'),
                 '/fr/contact/': ('/contact/', '/en/contact/'), '/fr/a-propos/': ('/about/', '/en/about/')}
        sitemap = self.client.get('/sitemap.xml').content.decode()
        for fr, (ar, en) in pairs.items():
            r = self.client.get(fr)
            self.assertContains(r, '<html lang="fr" dir="ltr">')
            self.assertContains(r, f'hreflang="ar" href="https://alagme.com{ar}"')
            self.assertContains(r, f'hreflang="en" href="https://alagme.com{en}"')
            self.assertIn(f'https://alagme.com{fr}</loc>', sitemap)
            self.assertNotContains(r, 'promo-bar')
            self.assertNotIn('X-Robots-Tag', r)
            self.assertContains(r, 'content="index, follow')
            for other in (ar, en):
                self.assertContains(self.client.get(other), f'hreflang="fr" href="https://alagme.com{fr}"')
        self.assertContains(self.client.get('/fr/programmes/'), 'cours par mois')  # sans prix

    @mock.patch('accounts.booking_alerts.notify_new')
    def test_booking(self, notify):
        from accounts.models import TrialBooking
        r = self.client.post('/fr/contact/', {'name': '', 'phone': ''})
        self.assertContains(r, 'Ce champ est obligatoire.')
        r = self.client.post('/fr/contact/', {'name': 'Amina', 'phone': '+33 6 12 34 56 78', 'country': 'France',
                                              'gender': 'female', 'notes': '8 ans'})
        self.assertRedirects(r, '/fr/contact/merci/')
        self.assertTrue(TrialBooking.objects.get().notes.startswith('[FR site]'))


class WeeklyContent20261206Tests(TestCase):
    def test_faqir_miskin_article_published_and_linked(self):
        from blog.models import Post
        slug = 'faqir-and-miskin-difference'
        self.assertEqual(Post.objects.get(slug=slug).status, 'published')
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        for src in ('tafsir-ayah-innama-as-sadaqatu-lil-fuqara', 'najwa-private-talk-in-the-quran'):
            self.assertContains(self.client.get(f'/blog/{src}/'), f'/blog/{slug}/')

    def test_question_redirects_to_article(self):
        from qna.views import question_redirects
        self.assertEqual(question_redirects().get('ما-الفرق-بين-الفقير-والمسكين-في-القرآن'), 'faqir-and-miskin-difference')


class SpeedAndSitemapIndexTests(TestCase):
    """سرعة: الخطوط جوه الصفحة، GTM بعد التحميل، اللوجو مضغوط؛ وفهرس خرايط الموقع بالأقسام"""

    def test_head(self):
        html = self.client.get('/').content.decode()
        self.assertIn("<style>@font-face{font-family:'IBM Plex Sans Arabic'", html)
        self.assertNotIn('css/fonts.css', html)
        self.assertIn("addEventListener('load'", html)
        self.assertIn('logo-wordmark-404.', html)
        self.assertNotIn('logo-wordmark.', html)
        self.assertIn('logo-mark-84', html)

    def test_sitemap_index(self):
        r = self.client.get('/sitemap-index.xml')
        self.assertContains(r, '/sitemap-ayat.xml')
        self.assertContains(r, '/sitemap-blog.xml')
        r = self.client.get('/sitemap-en-quran.xml')
        self.assertEqual(r.status_code, 200)
        self.assertIn('/en/quran/2/255/', r.content.decode())
        self.assertNotIn('/blog/', r.content.decode())
        self.assertEqual(self.client.get('/sitemap-nope.xml').status_code, 404)
        self.assertIn('Sitemap: ', self.client.get('/robots.txt').content.decode())
        self.assertIn('sitemap-index.xml', self.client.get('/robots.txt').content.decode())


class VerseOfDayTests(TestCase):
    """آية اليوم في الرئيسية"""

    def test_home(self):
        import datetime
        from learning.topics import verse_of_day
        a, b = verse_of_day(datetime.date(2026, 1, 1)), verse_of_day(datetime.date(2026, 1, 2))
        self.assertNotEqual((a['s'], a['a']), (b['s'], b['a']))
        v = verse_of_day()
        html = self.client.get('/').content.decode()
        self.assertIn('آية اليوم', html)
        self.assertIn(f'href="/quran/{v["s"]}/{v["a"]}/"', html)
        self.assertEqual(self.client.get('/en/').status_code, 200)


class InternalLinksTests(TestCase):
    """روابط داخلية: ذكر السور في المحتوى + روابط صفحة السورة"""

    def test_surah_links_filter(self):
        from core.templatetags.content_tags import surah_links
        html = surah_links('<h2>سورة الكهف</h2><p>اقرأ سورة الكهف ثم سورة الكهف و<a href="/x">سورة يس</a></p>')
        self.assertEqual(html.count('href="/quran/18/"'), 1)
        self.assertIn('<h2>سورة الكهف</h2>', html)
        self.assertNotIn('/quran/36/', html)

    def test_surah_page_links(self):
        html = self.client.get('/quran/2/').content.decode()
        for u in ('/quran/juz/1/', '/quran/page/2/', '/en/quran/2/', '/quran/topics/'):
            self.assertIn(u, html)


class InternalLinksMoreTests(TestCase):
    def test_tafsir_and_en_surah(self):
        html = self.client.get('/quran/2/tafsir/').content.decode()
        for u in ('/quran/juz/1/', '/quran/page/2/', '/en/quran/2/', '/quran/topics/'):
            self.assertIn(u, html)
        html = self.client.get('/en/quran/2/').content.decode()
        self.assertIn('/en/quran/juz/1/', html)
        self.assertIn('/en/quran/topics/', html)


class GscInstantSubmitTests(TestCase):
    def test_stamp_and_submit_all(self):
        from unittest import mock
        from core import gsc
        a = gsc.content_stamp()
        with mock.patch.dict('os.environ', {'RAILWAY_GIT_COMMIT_SHA': 'abcdef1234567890'}):
            self.assertNotEqual(gsc.content_stamp(), a)
        s = mock.Mock()
        s.put.return_value.status_code = 200
        gsc.submit_all(s)
        urls = [c.args[0] for c in s.put.call_args_list]
        self.assertEqual(len(urls), 2)
        self.assertTrue(any('sitemap-index.xml' in u for u in urls))


class WeeklyContent20261210Tests(TestCase):
    def test_improve_voice_article_published_and_linked(self):
        from blog.models import Post
        slug = 'improve-voice-quran-recitation'
        self.assertEqual(Post.objects.get(slug=slug).status, 'published')
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        for src in ('taghanni-quran-maqamat', 'recitation-speeds-tahqiq-tadwir-hadr'):
            self.assertContains(self.client.get(f'/blog/{src}/'), f'/blog/{slug}/')

    def test_question_redirects_to_article(self):
        from qna.views import question_redirects
        self.assertEqual(question_redirects().get('كيف-أقرأ-القرآن-بصوت-جميل-وأحسن-صوتي-في-التلاوة'),
                         'improve-voice-quran-recitation')


class GscPickUrlsTests(TestCase):
    def test_bulk_quran_pages_after_articles_and_questions(self):
        from core import gsc
        from core.models import GscUrlStatus
        now = timezone.now()
        found = {f'https://alagme.com/quran/2/{a}/': None for a in range(1, 50)}
        found.update({'https://alagme.com/quran/page/5/': None, 'https://alagme.com/en/quran/1/1/': None,
                      'https://alagme.com/blog/old-post/': None, 'https://alagme.com/questions/question/q1/': now,
                      'https://alagme.com/quran/2/': None})
        GscUrlStatus.objects.create(url='https://alagme.com/blog/old-post/', verdict='NEUTRAL',
                                    checked_at=now - timezone.timedelta(days=5))
        picked = gsc.pick_urls(found, 4)
        self.assertEqual(picked[:3], ['https://alagme.com/questions/question/q1/', 'https://alagme.com/quran/2/',
                                      'https://alagme.com/blog/old-post/'])
        self.assertTrue(gsc.is_bulk(picked[3]))
        self.assertFalse(gsc.is_bulk('https://alagme.com/quran/2/'))
        self.assertTrue(gsc.is_bulk('https://alagme.com/en/quran/1/1/'))


class DeferredTagsTests(TestCase):
    def test_google_tags_load_after_page_not_in_head(self):
        html = self.client.get('/').content.decode()
        self.assertNotIn('<script async src="https://www.googletagmanager.com/gtag/js', html)
        self.assertIn("gtag('config', 'AW-18213459162')", html)
        self.assertIn('})(window,document,2500);', html)
        self.assertNotIn("'pointerdown','keydown','touchstart','scroll'", html)

    def test_thank_you_loads_tags_without_delay(self):
        from django.template.loader import render_to_string
        html = render_to_string('accounts/thank_you.html', {})
        self.assertIn('})(window,document,0);', html)


class PostImageUploadTests(TestCase):
    def test_image_still_full_for_storage_after_cloudinary_upload(self):
        """رفع Cloudinary الأول بيقرا الملف لآخره، وstorage بتاع Cloudinary (USE_CLOUDINARY_MEDIA) بيبعت
        الملف من مكانه الحالي من غير ما يرجع لأوله؛ كان بيوصل فاضي = BadRequest: Empty file = 500."""
        from unittest import mock
        from django.core.files.storage import Storage
        from django.core.files.uploadedfile import SimpleUploadedFile
        from accounts.models import User
        from blog.models import Category, Post
        data = b'\x89PNG\r\n\x1a\n' + b'x' * 500
        seen = {}

        class CloudLikeStorage(Storage):  # زي cloudinary_storage: بيقرا من المكان الحالي
            def _save(self, name, content):
                seen['stored'] = len(content.read())
                return name

            def exists(self, name):
                return False

            def url(self, name):
                return '/m/' + name

        def fake_upload(f, **kw):
            seen['uploaded'] = len(f.read())
            return {'secure_url': 'https://res.cloudinary.com/demo/image/upload/t.png'}

        field = Post._meta.get_field('image')
        with mock.patch.object(field, 'storage', CloudLikeStorage()), \
                mock.patch('blog.models.cloudinary.uploader.upload', side_effect=fake_upload):
            u = User.objects.create(username='imgtest')
            c = Category.objects.create(name='اختبار', slug='img-test-cat')
            p = Post(title='t', slug='img-test', author=u, category=c, content='x', status='draft',
                     image=SimpleUploadedFile('t.png', data, content_type='image/png'))
            p.save()
        self.assertEqual(seen['uploaded'], len(data))
        self.assertEqual(seen['stored'], len(data))
        self.assertEqual(p.cloud_url, 'https://res.cloudinary.com/demo/image/upload/t.png')


class CtrTitlePunctuationTests(TestCase):
    def test_arabic_punctuation_does_not_stick_to_query(self):
        from core.ctr_optimizer import build_title, _words
        t = 'كيف تختم مراجعة القرآن كل شهر؟ خطة عملية للمراجعة اليومية'
        self.assertNotIn('شهر؟', _words(t))
        self.assertEqual(build_title('جدول مراجعة القرآن الكريم في شهر', t),
                         'جدول مراجعة القرآن الكريم في شهر | مؤسسة العجمي')
        self.assertIn('أَحْكَامُ', _words('أَحْكَامُ النُّونِ، والميم'))

    def test_migration_cleans_running_test_title(self):
        import importlib
        from django.apps import apps
        from accounts.models import User
        from blog.models import Category, Post
        from core.models import SerpTitleTest
        mig = importlib.import_module('core.migrations.0022_fix_ctr_title_punctuation')
        u = User.objects.create(username='ctrp')
        c = Category.objects.create(name='ت', slug='ctrp-cat')
        bad = 'جدول مراجعة القرآن الكريم في شهر؟ | مؤسسة العجمي'
        p = Post.objects.create(title='x', slug='ctrp', author=u, category=c, content='x', status='draft', serp_title=bad)
        t = SerpTitleTest.objects.create(post=p, query='q', old_title='o', new_title=bad)
        mig.fix(apps, None)
        p.refresh_from_db(); t.refresh_from_db()
        self.assertEqual(t.new_title, 'جدول مراجعة القرآن الكريم في شهر | مؤسسة العجمي')
        self.assertEqual(p.serp_title, t.new_title)


class GscJumpLinkMergeTests(TestCase):
    def test_fragment_and_query_variants_merge_into_one_page(self):
        from core import gsc
        from core.models import GscPagePerformance
        base = 'https://alagme.com/blog/madd-types-tajweed/'
        rows = [
            {'keys': [base, 'انواع المدود'], 'clicks': 3, 'impressions': 300, 'position': 7.0},
            {'keys': [base + '#المد-الطبيعي', 'انواع المدود'], 'clicks': 0, 'impressions': 100, 'position': 9.0},
            {'keys': [base + '#المد-اللازم', 'المدود'], 'clicks': 1, 'impressions': 100, 'position': 9.0},
            {'keys': [base + '?utm_source=x', 'المدود'], 'clicks': 0, 'impressions': 0, 'position': 0},
        ]

        class R:
            def raise_for_status(self):
                pass

            def json(self):
                return {'rows': rows}

        class S:
            def post(self, *a, **k):
                return R()

        self.assertEqual(gsc.sync_performance(S()), 1)
        p = GscPagePerformance.objects.get()
        self.assertEqual((p.url, p.impressions, p.clicks), (base, 500, 4))
        self.assertEqual(p.position, 7.8)
        self.assertTrue(p.top_queries.startswith('انواع المدود (400)، المدود (100)'))


class ViewCountsTests(TestCase):
    def _post(self):
        from accounts.models import User
        from blog.models import Category, Post
        u = User.objects.create(username='vc')
        c = Category.objects.create(name='مشاهدات', slug='vc-cat')
        return Post.objects.create(title='مقال المشاهدات', slug='vc-post', author=u, category=c,
                                   content='كلام ' * 400, status='published')

    def test_real_visit_counts_bot_does_not(self):
        from django.core.cache import cache
        cache.clear()
        p = self._post()
        ua = 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131.0 Mobile Safari/537.36'
        r = self.client.get(f'/blog/{p.slug}/', HTTP_USER_AGENT=ua)
        self.assertContains(r, f"/hit/p/{p.pk}/")  # العدّ من المتصفح
        p.refresh_from_db()
        self.assertEqual(p.views_count, 0)  # فتح الصفحة لوحده مابيعدّش (عشان كاش Cloudflare)
        self.assertEqual(self.client.post(f'/hit/p/{p.pk}/', HTTP_USER_AGENT=ua).status_code, 204)
        self.client.post(f'/hit/p/{p.pk}/', HTTP_USER_AGENT=ua)  # نفس الزائر في نص ساعة: مرة واحدة
        self.client.post(f'/hit/p/{p.pk}/', HTTP_USER_AGENT='Mozilla/5.0 (compatible; Googlebot/2.1)')
        self.client.post(f'/hit/p/{p.pk}/', HTTP_USER_AGENT='')
        p.refresh_from_db()
        self.assertEqual(p.views_count, 1)
        self.assertEqual(self.client.get(f'/hit/p/{p.pk}/', HTTP_USER_AGENT=ua).status_code, 405)
        r = self.client.get(f'/blog/{p.slug}/', HTTP_USER_AGENT=ua)
        self.assertContains(r, '1 قراءة')

    def test_traffic_admin_page(self):
        from accounts.models import User
        p = self._post()
        type(p).objects.filter(pk=p.pk).update(views_count=1234)
        self.assertEqual(self.client.get('/admin/traffic/').status_code, 302)  # للأدمن بس
        admin = User.objects.create_superuser('boss', 'b@x.com', 'pw-test-123')
        self.client.force_login(admin)
        r = self.client.get('/admin/traffic/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, '>1234<')
        self.assertContains(r, 'مقال المشاهدات')
        self.assertContains(self.client.get('/admin/blog/post/'), '/admin/traffic/')


class QuestionMergeTests(TestCase):
    def test_merge_file_is_consistent(self):
        import json
        from pathlib import Path
        base = Path(__file__).resolve().parents[1] / 'content_seed'
        merges = json.loads((base / 'question_merges.json').read_text())
        self.assertGreaterEqual(len(merges), 20)
        self.assertFalse(set(merges.values()) & set(merges), 'سؤال أساسي مدموج هو كمان')
        self.assertFalse(set(merges) & set(json.loads((base / 'question_redirects.json').read_text())))

    def test_duplicate_redirects_to_canonical_and_is_hidden(self):
        from qna.views import question_redirects
        u = get_user_model().objects.create_user('qm', 'qm@example.com', 'x')
        cat = QuestionCategory.objects.create(name='تجويد', slug='tajweed-qm')
        for slug, title in (('ما-هي-السور-المسبحات-في-القرآن', 'ما هي السور «المسبِّحات» في القرآن؟'),
                            ('ما-هي-المسبحات', 'ما هي «المسبّحات»؟')):
            PublicQuestion.objects.get_or_create(slug=slug, defaults={'title': title, 'question_text': 'x',
                                                                      'category': cat, 'status': 'approved'})
        self.assertEqual(question_redirects()['ما-هي-السور-المسبحات-في-القرآن'], 'q:ما-هي-المسبحات')
        r = self.client.get('/questions/question/ما-هي-السور-المسبحات-في-القرآن/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], '/questions/question/%D9%85%D8%A7-%D9%87%D9%8A-%D8%A7%D9%84%D9%85%D8%B3%D8%A8%D8%AD%D8%A7%D8%AA/')
        self.assertEqual(self.client.get('/questions/question/ما-هي-المسبحات/').status_code, 200)
        html = self.client.get('/questions/?search=المسبحات').content.decode()
        self.assertNotIn('السور «المسبِّحات» في القرآن', html)

    def test_duplicate_of_article_redirected_question_goes_to_article(self):
        import qna.views as v
        v._QUESTION_REDIRECTS = None
        old = v.question_redirects
        try:
            from unittest import mock
            from pathlib import Path
            real = Path.read_text

            def fake(self, *a, **k):
                if self.name == 'question_merges.json':
                    return '{"dup-x": "ما-الفرق-بين-الفقير-والمسكين-في-القرآن"}'
                return real(self, *a, **k)
            with mock.patch.object(Path, 'read_text', fake):
                self.assertEqual(v.question_redirects()['dup-x'], 'faqir-and-miskin-difference')
        finally:
            v._QUESTION_REDIRECTS = None


class LessonReminderTests(TestCase):
    def setUp(self):
        from accounts.models import FCMToken
        self.country = Country.objects.create(name='مصر-تذكير')
        self.teacher = Teacher.objects.create(name='فاطمة أحمد')
        self.s_user = User.objects.create_user('stud-rem', password='pass12345', user_type='student')
        self.student = Student.objects.create(country=self.country, teacher=self.teacher, name='يوسف', month='ديسمبر',
                                              phone='01033333333', guardian_phone='01044444444', user=self.s_user)
        FCMToken.objects.create(token='tok-student', user=self.s_user)
        self.sent = []

    def send(self, users, title, body, url='/', tag=''):
        self.sent.append((users[0].username, title, body, url, tag))

    def test_hour_then_soon_once_each(self):
        from core.lesson_reminders import send_due
        now = timezone.now()
        lesson = Lesson.objects.create(student=self.student, teacher=self.teacher, scheduled_at=now + timezone.timedelta(minutes=55))
        self.assertEqual(send_due(now, self.send), 1)
        self.assertEqual(send_due(now, self.send), 0)  # مايتكررش
        self.assertIn('بعد ساعة', self.sent[0][2])
        self.assertIn('مع المعلمة فاطمة', self.sent[0][2])
        self.assertEqual(self.sent[0][3], '/student-portal/')
        later = now + timezone.timedelta(minutes=47)  # فاضل 8 دقايق
        self.assertEqual(send_due(later, self.send), 1)
        self.assertIn('قربت تبدأ', self.sent[1][1])
        self.assertIn('10 دقايق', self.sent[1][2])
        lesson.refresh_from_db()
        self.assertEqual(lesson.reminder_stage, 2)
        self.assertEqual(send_due(later, self.send), 0)

    def test_skips_cancelled_far_past_and_students_without_push(self):
        from core.lesson_reminders import send_due
        now = timezone.now()
        Lesson.objects.create(student=self.student, teacher=self.teacher, status='cancelled',
                              scheduled_at=now + timezone.timedelta(minutes=40))
        Lesson.objects.create(student=self.student, teacher=self.teacher, scheduled_at=now + timezone.timedelta(hours=3))
        Lesson.objects.create(student=self.student, teacher=self.teacher, scheduled_at=now - timezone.timedelta(minutes=5))
        other = Student.objects.create(country=self.country, teacher=self.teacher, name='بلا إشعارات', month='ديسمبر',
                                       phone='01055555555', guardian_phone='01066666666',
                                       user=User.objects.create_user('nopush', password='x', user_type='student'))
        Lesson.objects.create(student=other, teacher=self.teacher, scheduled_at=now + timezone.timedelta(minutes=40))
        self.assertEqual(send_due(now, self.send), 0)

    def test_late_added_lesson_gets_soon_reminder_only(self):
        from core.lesson_reminders import send_due
        now = timezone.now()
        Lesson.objects.create(student=self.student, teacher=self.teacher, scheduled_at=now + timezone.timedelta(minutes=20))
        self.assertEqual(send_due(now, self.send), 1)
        self.assertIn('قربت تبدأ', self.sent[0][1])
        self.assertEqual(send_due(now, self.send), 0)

    def test_portal_shows_reminder_card_and_push_script(self):
        self.client.force_login(self.s_user)
        r = self.client.get('/student-portal/')
        self.assertContains(r, 'فعّل تذكير الحلقات')
        self.assertContains(r, 'data-push-enable')
        self.assertNotContains(r, 'id="push-js"')  # البوابة بتستخدم تسجيل الشات نفسه (chat/_live.html)

    def test_site_pages_use_push_js_without_inline_csrf(self):
        html = self.client.get('/').content.decode()
        self.assertIn('id="push-js"', html)
        self.assertNotIn('initPush', html)

    def test_cross_site_token_is_not_linked_to_account(self):
        import json as _json
        from accounts.models import FCMToken
        self.client.force_login(self.s_user)
        self.client.post('/save-fcm-token/', data=_json.dumps({'token': 'evil'}), content_type='application/json',
                         HTTP_ORIGIN='https://evil.example', HTTP_SEC_FETCH_SITE='cross-site')
        self.assertIsNone(FCMToken.objects.get(token='evil').user)
        self.client.post('/save-fcm-token/', data=_json.dumps({'token': 'mine'}), content_type='application/json',
                         HTTP_ORIGIN='http://testserver', HTTP_SEC_FETCH_SITE='same-origin')
        self.assertEqual(FCMToken.objects.get(token='mine').user, self.s_user)


@override_settings(EDGE_CACHE_FORCE=True)
class EdgeCacheTests(TestCase):
    UA = 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131.0 Mobile Safari/537.36'

    def _post(self):
        from blog.models import Category, Post
        u = User.objects.create_user('ec-author', password='x')
        c = Category.objects.create(name='كاش', slug='ec-cat')
        return Post.objects.create(title='مقال الكاش', slug='ec-post', author=u, category=c,
                                   content='كلام ' * 400, status='published', allow_comments=True)

    def test_public_pages_are_cacheable_without_cookies(self):
        p = self._post()
        for url in ('/quran/2/255/', f'/blog/{p.slug}/', '/adhkar/morning/', '/', '/pricing/', '/programs/nourania/',
                    '/en/pricing/', '/fr/programmes/', '/online-quran/'):
            r = self.client.get(url, HTTP_USER_AGENT=self.UA)
            self.assertEqual(r.status_code, 200, url)
            self.assertFalse(r.cookies, url)
            self.assertIn('public', r.get('Cache-Control', ''), url)
            self.assertIn('s-maxage=', r['Cache-Control'], url)
        html = self.client.get(f'/blog/{p.slug}/').content.decode()
        self.assertIn('data-csrf-lazy', html)
        self.assertIn('js/csrf.', html)

    def test_private_cases_are_not_cached(self):
        self._post()
        self.assertNotIn('public', self.client.get('/contact/').get('Cache-Control', ''))
        self.assertNotIn('public', self.client.get('/admin/login/').get('Cache-Control', ''))
        # صفحة البلد بتحوّل الزائر لصفحة بلده: متتخزنش
        self.assertNotIn('public', self.client.get('/online-quran/egypt/', HTTP_USER_AGENT=self.UA).get('Cache-Control', ''))
        self.client.cookies['sessionid'] = 'x'
        self.assertNotIn('public', self.client.get('/quran/2/255/').get('Cache-Control', ''))
        del self.client.cookies['sessionid']
        self.client.force_login(User.objects.create_user('ec-user', password='x'))
        self.assertNotIn('public', self.client.get('/quran/2/255/').get('Cache-Control', ''))

    @override_settings(EDGE_CACHE_FORCE=False)
    def test_off_without_cloudflare_token(self):
        self.assertNotIn('public', self.client.get('/quran/2/255/').get('Cache-Control', ''))

    def test_csrf_endpoint_gives_token_for_lazy_forms(self):
        r = self.client.get('/csrf/')
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()['token'])
        self.assertIn('csrftoken', r.cookies)
        self.assertIn('no-cache', r['Cache-Control'])

    def test_purge_once_per_deploy(self):
        from unittest import mock
        from core import edge_cache
        from core.indexnow_scheduler import _claim
        env = {'CLOUDFLARE_API_TOKEN': 't', 'CLOUDFLARE_ZONE_ID': 'z', 'RAILWAY_GIT_COMMIT_SHA': 'abc123'}
        with mock.patch.dict('os.environ', env), mock.patch.object(edge_cache, '_purge', return_value=True) as purge:
            self.assertTrue(edge_cache.purge_after_deploy(_claim))
            self.assertFalse(edge_cache.purge_after_deploy(_claim))
            self.assertEqual(purge.call_count, 1)
            self.assertEqual(purge.call_args[0][0], {'purge_everything': True})


@override_settings(ADMIN_ALERTS_IN_TESTS=True)
class AdminAlertsTests(TestCase):
    def setUp(self):
        from django.core.cache import cache
        cache.clear()
        self.sent = []
        patcher = mock.patch('accounts.notifications.send_in_background', side_effect=lambda f, *a, **k: self.sent.append(a))
        patcher.start()
        self.addCleanup(patcher.stop)

    def titles(self):
        return [a[0] for a in self.sent]

    def test_comment_answer_report_participant(self):
        from blog.models import Category, Comment, Post
        from qna.models import CommunityAnswer, QuestionReport
        u = User.objects.create_user('aa-author', password='x')
        post = Post.objects.create(title='مقال', slug='aa-post', author=u, category=Category.objects.create(name='ت', slug='aa-c'),
                                   content='x', status='published')
        Comment.objects.create(post=post, author_name='سارة', author_email='s@x.com', content='جزاكم الله خيرا')
        cat = QuestionCategory.objects.create(name='تجويد', slug='aa-qc')
        q = PublicQuestion.objects.create(title='سؤال', slug='aa-q', question_text='x', category=cat, status='approved')
        CommunityAnswer.objects.create(question=q, answer_text='إجابة', visitor_name='أحمد')
        QuestionReport.objects.create(question=q, report_type=QuestionReport._meta.get_field('report_type').choices[0][0],
                                      description='غلط', reporter_ip='1.2.3.4')
        joined = ' | '.join(self.titles())
        self.assertIn('💬 تعليق جديد', joined)
        self.assertIn('🗣️ إجابة جديدة من أحمد', joined)
        self.assertIn('🚩 إبلاغ جديد', joined)

    def test_teacher_absent_and_complaint(self):
        country = Country.objects.create(name='مصر-تنبيه')
        teacher = Teacher.objects.create(name='منى')
        student = Student.objects.create(country=country, teacher=teacher, name='علي', month='ديسمبر',
                                         phone='0107', guardian_phone='0108')
        lesson = Lesson.objects.create(student=student, teacher=teacher, scheduled_at=timezone.now())
        self.assertFalse(self.sent)
        lesson.status = 'teacher_absent'
        lesson.save()
        lesson.notes = 'x'
        lesson.save()  # مفيش تغيير في الحالة: مايتبعتش تاني
        from core.models import TeacherComplaint
        TeacherComplaint.objects.create(teacher=teacher, description='اتأخرت')
        titles = self.titles()
        self.assertEqual(sum('محضرتش' in t for t in titles), 1)
        self.assertTrue(any('شكوى على المعلمة منى' in t for t in titles))

    def test_server_error_alert_throttled(self):
        import logging
        from core.admin_alerts import ServerErrorAlertHandler
        h = ServerErrorAlertHandler()
        req = mock.Mock(path='/blog/x/')
        for _ in range(3):
            rec = logging.LogRecord('django.request', logging.ERROR, __file__, 1, 'Internal Server Error', None, None)
            rec.request = req
            h.emit(rec)
        self.assertEqual(self.titles(), ['⚠️ خطأ في الموقع'])

    def test_deploy_announced_once(self):
        from core.admin_alerts import announce_deploy
        from core.indexnow_scheduler import _claim
        with mock.patch.dict('os.environ', {'RAILWAY_GIT_COMMIT_SHA': 'deadbeef', 'RAILWAY_GIT_COMMIT_MESSAGE': 'New article: X (#300)\n\nbody'}):
            announce_deploy(_claim)
            announce_deploy(_claim)
        self.assertEqual(self.titles(), ['🚀 تحديث جديد اتنشر على الموقع'])
        self.assertEqual(self.sent[0][1], 'New article: X (#300)')

    def test_visitor_prompt_shipped(self):
        from django.contrib.staticfiles import finders
        js = open(finders.find('js/push.js'), encoding='utf-8').read()
        self.assertIn('askEveryone', js)
        self.assertIn('تحب يوصلك إشعار بكل مقال وسؤال جديد؟', js)


class IndexNowFingerprintTests(TestCase):
    """صفحات الكود (مالهاش lastmod): نبلّغ IndexNow لما محتواها يتغير بس"""

    def setUp(self):
        from core.models import IndexNowPing
        self.Ping = IndexNowPing

    def test_page_text_uses_title_description_and_main_only(self):
        from core.indexnow_fingerprint import page_text
        html = ('<html><head><title>عنوان</title><meta name="description" content="وصف">'
                '<link rel="stylesheet" href="/static/site.abc123.css"></head><body><nav>قائمة</nav>'
                '<main id="main"><h1>محتوى</h1><script>var x=1</script><p>فقرة &amp; نص</p></main>'
                '<footer>فوتر</footer></body></html>')
        self.assertEqual(page_text(html), 'عنوان وصف محتوى فقرة & نص')

    def test_pings_new_and_changed_pages_only(self):
        from core import indexnow_fingerprint as f
        with mock.patch('core.indexnow.send_indexnow_batch', return_value=True) as send:
            self.assertEqual(f.run(['/about/']), 1)
            url = send.call_args[0][0][0]
            self.assertEqual(url, 'https://alagme.com/about/')
            row = self.Ping.objects.get(url=url)
            self.assertEqual(len(row.content_hash), 40)
            send.reset_mock()
            self.assertEqual(f.run(['/about/']), 0)       # نفس المحتوى: مفيش تبليغ
            send.assert_not_called()
            self.Ping.objects.filter(url=url).update(content_hash='0' * 40, pinged_at=timezone.now() - timezone.timedelta(days=4))
            self.assertEqual(f.run(['/about/']), 1)       # المحتوى اتغير: نبلّغ
            self.Ping.objects.filter(url=url).update(content_hash='0' * 40, pinged_at=timezone.now())
            send.reset_mock()
            self.assertEqual(f.run(['/about/']), 0)       # اتبلّغ بيها النهارده: نستنى
            send.assert_not_called()

    def test_failed_send_keeps_old_state(self):
        from core import indexnow_fingerprint as f
        with mock.patch('core.indexnow.send_indexnow_batch', return_value=False):
            self.assertEqual(f.run(['/about/']), 0)
        self.assertFalse(self.Ping.objects.filter(url='https://alagme.com/about/').exists())

    def test_runs_once_per_deploy(self):
        from core import indexnow_fingerprint as f
        from core.indexnow_scheduler import _claim
        with mock.patch.dict('os.environ', {'RAILWAY_GIT_COMMIT_SHA': 'abc123'}), \
                mock.patch.object(f, 'run', return_value=2) as run:
            self.assertEqual(f.run_if_due(_claim), 2)
            self.assertIsNone(f.run_if_due(_claim))
            self.assertEqual(run.call_count, 1)

    def test_sections_cover_code_pages(self):
        from core.indexnow_fingerprint import section_paths
        paths = section_paths()
        self.assertIn('/quran/hifz-plan/', paths)
        self.assertNotIn('/quran/2/255/', paths)


class StaffFilesTests(TestCase):
    """ملف المعلمة/المشرفة: الخبرة والإجازة، وورق البطاقة اللي محدش يشوفه غير الإدارة"""

    @staticmethod
    def _png(color=(200, 30, 30)):
        from io import BytesIO
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile
        buf = BytesIO()
        Image.new('RGB', (2600, 1600), color).save(buf, 'PNG')
        return SimpleUploadedFile('id.png', buf.getvalue(), content_type='image/png')

    def setUp(self):
        U = get_user_model()
        self.admin = U.objects.create_superuser('staffadm', 'sa@example.com', 'x-Pass-12345')
        self.client.force_login(self.admin)

    def test_add_teacher_with_profile_and_id_card(self):
        from core.models import StaffDocument
        r = self.client.post(reverse('add_teacher'), {
            'name': 'أ. منى', 'level': 'advanced', 'experience_years': '7', 'has_ijaza': '1',
            'ijaza_details': 'حفص عن عاصم', 'doc_id_front': self._png(),
        })
        t = Teacher.objects.get(name='أ. منى')
        self.assertRedirects(r, reverse('teacher_detail', args=[t.id]), fetch_redirect_response=False)
        self.assertEqual((t.level, t.experience_years, t.has_ijaza, t.ijaza_details), ('advanced', 7, True, 'حفص عن عاصم'))
        doc = StaffDocument.objects.get(teacher=t, kind='id_front')
        self.assertEqual(doc.content_type, 'image/jpeg')
        from io import BytesIO
        from PIL import Image
        self.assertLessEqual(max(Image.open(BytesIO(bytes(doc.content))).size), 2000)
        page = self.client.get(reverse('teacher_detail', args=[t.id])).content.decode()
        self.assertIn('متقدمة', page)
        self.assertIn(reverse('staff_document', args=[doc.id]), page)

    def test_documents_are_admin_only_and_not_cached(self):
        from core.models import StaffDocument
        t = Teacher.objects.create(name='أ. سارة')
        self.client.post(reverse('edit_teacher', args=[t.id]), {'name': 'أ. سارة', 'doc_id_back': self._png()})
        doc = StaffDocument.objects.get(teacher=t, kind='id_back')
        url = reverse('staff_document', args=[doc.id])
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r['Content-Type'], 'image/jpeg')
        self.assertIn('no-store', r['Cache-Control'])
        # المعلمة نفسها والمشرفة والزائر مايشوفوهاش
        U = get_user_model()
        teacher_user = U.objects.create_user('t_sara', password='x-Pass-12345')
        t.user = teacher_user
        t.save()
        for user in (teacher_user, None):
            self.client.logout()
            if user:
                self.client.force_login(user)
            r = self.client.get(url)
            self.assertNotEqual(r.status_code, 200)
            self.assertNotEqual(r.get('Content-Type'), 'image/jpeg')

    def test_replacing_and_deleting_a_document(self):
        from core.models import StaffDocument
        t = Teacher.objects.create(name='أ. هدى')
        self.client.post(reverse('edit_teacher', args=[t.id]), {'name': 'أ. هدى', 'doc_ijaza': self._png()})
        self.client.post(reverse('edit_teacher', args=[t.id]), {'name': 'أ. هدى', 'doc_ijaza': self._png((0, 90, 200))})
        self.assertEqual(StaffDocument.objects.filter(teacher=t, kind='ijaza').count(), 1)
        doc = StaffDocument.objects.get(teacher=t)
        self.client.post(reverse('delete_staff_document', args=[doc.id]))
        self.assertFalse(StaffDocument.objects.filter(teacher=t).exists())

    def test_bad_file_is_rejected(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from core.models import StaffDocument
        t = Teacher.objects.create(name='أ. ريم')
        r = self.client.post(reverse('edit_teacher', args=[t.id]), {
            'name': 'أ. ريم', 'doc_id_front': SimpleUploadedFile('x.exe', b'MZ\x90\x00binary', content_type='application/octet-stream'),
        }, follow=True)
        self.assertFalse(StaffDocument.objects.filter(teacher=t).exists())
        self.assertContains(r, 'صورة (JPG أو PNG) أو PDF')

    def test_pdf_is_kept_as_pdf(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from core.models import StaffDocument
        t = Teacher.objects.create(name='أ. نور')
        self.client.post(reverse('edit_teacher', args=[t.id]), {
            'name': 'أ. نور', 'doc_ijaza': SimpleUploadedFile('ijaza.pdf', b'%PDF-1.4\n%fake\n', content_type='application/pdf'),
        })
        doc = StaffDocument.objects.get(teacher=t)
        self.assertTrue(doc.is_pdf)

    def test_supervisor_profile_and_documents(self):
        from core.models import StaffDocument
        r = self.client.post(reverse('add_supervisor'), {'name': 'أ. فاطمة', 'level': 'intermediate', 'experience_years': '4'})
        sup = Supervisor.objects.get(name='أ. فاطمة')
        self.assertEqual((sup.level, sup.experience_years, sup.has_ijaza), ('intermediate', 4, False))
        self.client.post(reverse('edit_supervisor', args=[sup.id]), {
            'name': 'أ. فاطمة', 'level': 'advanced', 'has_ijaza': 'on', 'ijaza_details': 'ورش', 'doc_id_front': self._png(),
        })
        sup.refresh_from_db()
        self.assertEqual((sup.level, sup.has_ijaza, sup.ijaza_details), ('advanced', True, 'ورش'))
        self.assertTrue(StaffDocument.objects.filter(supervisor=sup, kind='id_front').exists())
        page = self.client.get(reverse('supervisors_list')).content.decode()
        self.assertIn('مجازة: ورش', page)
        self.assertIn(reverse('edit_supervisor', args=[sup.id]), page)


class UnifiedLoginTests(TestCase):
    """صفحة دخول واحدة: كل حساب بيروح على بوابته، والصفحات القديمة بتحوّل عليها"""

    def setUp(self):
        from django.core.cache import cache
        cache.clear()
        U = get_user_model()
        self.country = Country.objects.create(name='مصر-دخول')
        self.t_user = U.objects.create_user('t_login', password='x-Pass-12345')
        self.teacher = Teacher.objects.create(name='أ. دخول', user=self.t_user)
        self.s_user = U.objects.create_user('s_login', password='x-Pass-12345')
        self.student = Student.objects.create(country=self.country, teacher=self.teacher, name='طالب دخول', month='x', user=self.s_user)
        self.sup_user = U.objects.create_user('sup_login', password='x-Pass-12345')
        self.sup = Supervisor.objects.create(name='مشرفة دخول', user=self.sup_user)
        self.admin = U.objects.create_superuser('adm_login', 'al@example.com', 'x-Pass-12345')

    def _login(self, username, role='student', **extra):
        return self.client.post(reverse('portal_login'), {'username': username, 'password': 'x-Pass-12345', 'as': role, **extra})

    def test_each_account_goes_to_its_own_portal(self):
        for username, home in (('s_login', 'student_portal_home'), ('t_login', 'teacher_portal_home'),
                               ('sup_login', 'supervisor_portal_home'), ('adm_login', 'dashboard_home')):
            self.client.logout()
            # الدور اللي اتختار فوق مايفرقش: التوجيه من الحساب نفسه
            r = self._login(username, role='teacher')
            self.assertEqual(r['Location'], reverse(home), username)

    def test_page_and_menu(self):
        r = self.client.get(reverse('portal_login') + '?as=supervisor')
        self.assertContains(r, 'تسجيل الدخول')
        self.assertContains(r, 'value="supervisor" checked')
        self.assertContains(r, 'noindex')
        home = self.client.get('/').content.decode()
        self.assertIn(reverse('portal_login'), home)
        self.assertNotIn('دخول الطلاب', home)

    def test_old_login_pages_redirect_to_the_single_page(self):
        for name, role in (('student_login', 'student'), ('teacher_login', 'teacher'), ('supervisor_login', 'supervisor')):
            r = self.client.get(reverse(name))
            self.assertEqual(r['Location'], reverse('portal_login') + f'?as={role}')
        self.assertEqual(self.client.get('/accounts/login/')['Location'], reverse('portal_login') + '?as=student')
        # حساب طالب بيحاول يفتح بورتال المعلمة -> بيرجع لبوابته هو
        self.client.force_login(self.s_user)
        r = self.client.get(reverse('teacher_portal_home'), follow=True)
        self.assertEqual(r.redirect_chain[-1][0], reverse('student_portal_home'))

    def test_wrong_password_and_lockout(self):
        r = self.client.post(reverse('portal_login'), {'username': 's_login', 'password': 'nope'})
        self.assertContains(r, 'اسم المستخدم أو كلمة السر غلط')
        for _ in range(10):
            self.client.post(reverse('portal_login'), {'username': 's_login', 'password': 'nope'})
        r = self._login('s_login')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'محاولات غلط كتير')
        self.assertFalse('_auth_user_id' in self.client.session)

    def test_safe_next_only(self):
        r = self._login('s_login', next=reverse('student_chat'))
        self.assertEqual(r['Location'], reverse('student_chat'))
        self.client.logout()
        r = self._login('s_login', next='https://evil.example/')
        self.assertEqual(r['Location'], reverse('student_portal_home'))


class ClassJoinAndLatenessTests(TestCase):
    """المشرفة بتسجل الحلقة، والمعلمة والطالب بيدخلوا من زرار على الموقع (والتأخير بيتحسب لوحده)"""

    def setUp(self):
        from datetime import timedelta
        U = get_user_model()
        self.country = Country.objects.create(name='مصر-حلقات')
        self.sup_user = U.objects.create_user('sup_cls', password='x-Pass-12345')
        self.sup = Supervisor.objects.create(name='مشرفة حلقات', user=self.sup_user)
        self.t_user = U.objects.create_user('t_cls', password='x-Pass-12345')
        self.teacher = Teacher.objects.create(name='أ. حلقات', user=self.t_user, supervisor=self.sup,
                                              meeting_link='https://meet.google.com/abc-defg-hij')
        self.s_user = U.objects.create_user('s_cls', password='x-Pass-12345')
        self.student = Student.objects.create(country=self.country, teacher=self.teacher, name='طالب حلقات', month='x', user=self.s_user)
        self.lesson = Lesson.objects.create(student=self.student, teacher=self.teacher,
                                            scheduled_at=timezone.now() - timedelta(minutes=12), duration_minutes=40)

    def test_meeting_link_validation(self):
        from core.models import is_meeting_link
        for ok in ('https://meet.google.com/abc-defg-hij', 'https://us05web.zoom.us/j/81234567890?pwd=x', 'https://zoom.us/my/teacher.name'):
            self.assertTrue(is_meeting_link(ok), ok)
        for bad in ('http://meet.google.com/abc-defg-hij', 'https://meet.google.com.evil.com/x', 'https://zoom.us.fake.net/j/1',
                    'https://wa.me/201012345678', 'https://meet.google.com/', 'https://user:pw@zoom.us/j/1', 'javascript:alert(1)'):
            self.assertFalse(is_meeting_link(bad), bad)
        self.client.force_login(self.t_user)
        self.client.post(reverse('teacher_meeting_link'), {'meeting_link': 'https://t.me/someone'})
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.meeting_link, 'https://meet.google.com/abc-defg-hij')
        self.client.post(reverse('teacher_meeting_link'), {'meeting_link': 'https://us05web.zoom.us/j/81234567890?pwd=x'})
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.meeting_link, 'https://us05web.zoom.us/j/81234567890?pwd=x')

    def test_teacher_join_records_lateness_and_opens_link(self):
        self.client.force_login(self.t_user)
        page = self.client.get(reverse('teacher_portal_home')).content.decode()
        self.assertIn('ادخلي الحلقة', page)
        r = self.client.post(reverse('teacher_mark_lesson_started', args=[self.lesson.id]))
        self.assertEqual(r['Location'], 'https://meet.google.com/abc-defg-hij')
        self.lesson.refresh_from_db()
        self.assertTrue(self.lesson.was_late)
        self.assertGreaterEqual(self.lesson.late_minutes(), 11)
        first = self.lesson.started_at
        self.client.post(reverse('teacher_mark_lesson_started', args=[self.lesson.id]))
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.started_at, first)  # أول دخول بس
        from core.models import TeacherActivity
        self.assertIn('متأخرة', TeacherActivity.objects.get(kind='joined').text())

    def test_join_only_near_class_time(self):
        from datetime import timedelta
        later = Lesson.objects.create(student=self.student, teacher=self.teacher, scheduled_at=timezone.now() + timedelta(hours=3))
        self.client.force_login(self.t_user)
        self.client.post(reverse('teacher_mark_lesson_started', args=[later.id]))
        later.refresh_from_db()
        self.assertIsNone(later.started_at)

    def test_teacher_can_no_longer_mark_status(self):
        self.client.force_login(self.t_user)
        self.client.post(reverse('teacher_mark_lesson', args=[self.lesson.id]), {'status': 'completed'})
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.status, 'scheduled')
        page = self.client.get(reverse('teacher_lessons_table')).content.decode()
        self.assertNotIn('✅ تمت</button>', page)

    def test_supervisor_marks_and_lateness_is_kept(self):
        self.lesson.mark_started()
        self.client.force_login(self.sup_user)
        page = self.client.get(reverse('supervisor_portal_home')).content.decode()
        self.assertIn('متأخرة', page)
        self.client.post(reverse('supervisor_mark_lesson', args=[self.lesson.id]), {'status': 'completed'})
        self.lesson.refresh_from_db()
        self.assertEqual((self.lesson.status, self.lesson.recorded_by, self.lesson.was_late), ('completed', 'supervisor', True))
        stats = self.teacher.monthly_lesson_stats()
        self.assertEqual(stats['late'], 1)
        self.assertGreaterEqual(stats['late_minutes_total'], 11)
        page = self.client.get(reverse('supervisor_teacher_detail', args=[self.teacher.id])).content.decode()
        self.assertIn('تأخيرات الشهر', page)

    def test_student_join_button(self):
        self.client.force_login(self.s_user)
        page = self.client.get(reverse('student_portal_home')).content.decode()
        self.assertIn('ادخل الحلقة', page)
        r = self.client.post(reverse('student_join_lesson', args=[self.lesson.id]))
        self.assertEqual(r['Location'], 'https://meet.google.com/abc-defg-hij')
        self.lesson.refresh_from_db()
        self.assertIsNotNone(self.lesson.student_joined_at)
        # طالب تاني مايقدرش يدخل حلقة مش بتاعته
        U = get_user_model()
        other = U.objects.create_user('s_cls2', password='x-Pass-12345')
        Student.objects.create(country=self.country, teacher=self.teacher, name='تاني', month='x', user=other)
        self.client.force_login(other)
        self.assertEqual(self.client.post(reverse('student_join_lesson', args=[self.lesson.id])).status_code, 404)

    def test_chat_allows_meet_and_zoom_only(self):
        from chat import filters
        self.assertFalse(filters.scan('لينك الحلقة https://us05web.zoom.us/j/81234567890?pwd=AbC').is_strong)
        self.assertFalse(filters.scan('https://meet.google.com/abc-defg-hij').is_strong)
        self.assertTrue(filters.scan('https://meet.google.com.evil.com/x').is_strong)
        self.assertTrue(filters.scan('https://bit.ly/x').is_strong)
        self.assertTrue(filters.scan('رقمي 01012345678 و https://zoom.us/j/81234567890').is_strong)


class StudentSignupAfterBookingTests(TestCase):
    """الحجز القصير وبعده تكملة التسجيل: الحساب بيتفتح علطول ومربوط بالحجز ده بس"""

    def _book(self, phone='+966501234567'):
        r = self.client.post(reverse('contact'), {
            'name': 'أم يوسف', 'country': 'السعودية', 'gender': 'male', 'phone': phone, 'notes': '',
        })
        self.assertRedirects(r, reverse('thank_you'), fetch_redirect_response=False)
        from accounts.models import TrialBooking
        return TrialBooking.objects.latest('id')

    def _form(self, **over):
        data = {'student_name': 'يوسف', 'age': '9', 'days': ['sat', 'mon'], 'time': '18:30', 'lessons': '8',
                'minutes': '40', 'program': 'nourania', 'password': 'yusuf-2026', 'password2': 'yusuf-2026',
                'tz': 'Asia/Riyadh', 'notes': 'بيحفظ جزء عم'}
        data.update(over)
        return data

    def test_signup_opens_the_portal_right_away(self):
        booking = self._book()
        page = self.client.get(reverse('thank_you')).content.decode()
        self.assertIn(reverse('student_signup'), page)
        r = self.client.post(reverse('student_signup'), self._form())
        self.assertRedirects(r, reverse('student_portal_home'), fetch_redirect_response=False)
        st = Student.objects.get(trial_booking_id=booking.pk)
        self.assertEqual((st.name, st.age, st.status, st.lessons_count, st.lesson_minutes), ('يوسف', 9, 'new', 8, 40))
        self.assertEqual(st.preferred_day_keys(), ['sat', 'mon'])
        self.assertEqual(st.time_zone, 'Asia/Riyadh')
        self.assertIsNone(st.teacher)
        self.assertEqual(st.user.username, '966501234567')
        self.assertEqual(st.guardian_phone, '+966501234567')
        self.assertEqual(st.country.name, 'السعودية')
        # التوقيت: 6:30 م الرياض = 5:30 م مصر
        self.assertIn('السبت، الاثنين', st.preferred_schedule_label())
        self.assertIn('6:30 م', st.preferred_schedule_label())
        self.assertIn('5:30 م بتوقيت مصر', st.preferred_schedule_label())
        portal = self.client.get(reverse('student_portal_home')).content.decode()
        self.assertIn('966501234567', portal)   # اسم المستخدم بيظهرله أول مرة
        self.assertIn('السبت، الاثنين', portal)
        booking.refresh_from_db()
        self.assertIn('فتح حساب على الموقع', booking.notes)

    def test_needs_a_booking_from_this_browser(self):
        r = self.client.get(reverse('student_signup'))
        self.assertRedirects(r, reverse('contact'), fetch_redirect_response=False)
        self._book()
        other = self.client_class()
        self.assertEqual(other.get(reverse('student_signup'))['Location'], reverse('contact'))

    def test_one_account_per_booking_submission(self):
        self._book()
        self.client.post(reverse('student_signup'), self._form())
        # نفس المتصفح بيبعت تاني من غير حجز جديد: مفيش حساب تاني
        r = self.client.post(reverse('student_signup'), self._form(student_name='تاني'))
        self.assertEqual(r['Location'], reverse('student_portal_home'))
        self.client.logout()
        r = self.client.post(reverse('student_signup'), self._form(student_name='تالت'))
        self.assertEqual(r['Location'], reverse('contact'))
        self.assertEqual(Student.objects.filter(status='new').count(), 1)

    def test_validation(self):
        self._book()
        r = self.client.post(reverse('student_signup'), self._form(days=[], age='abc', password2='other-pass'))
        self.assertEqual(r.status_code, 200)
        for msg in ('اختار يوم واحد على الأقل', 'اكتب سن الطالب', 'كلمتين السر مش زي بعض'):
            self.assertContains(r, msg)
        self.assertFalse(Student.objects.filter(status='new').exists())
        # التوقيت الغلط بيتساب فاضي من غير ما يوقف التسجيل
        self.client.post(reverse('student_signup'), self._form(tz='Mars/Base'))
        self.assertEqual(Student.objects.get(status='new').time_zone, '')

    def test_siblings_on_the_same_number_get_different_usernames(self):
        self._book('01012345678')
        self.client.post(reverse('student_signup'), self._form())
        self.client.logout()
        self._book('01012345678')
        self.client.post(reverse('student_signup'), self._form(student_name='أخوه'))
        names = sorted(Student.objects.filter(status='new').values_list('user__username', flat=True))
        self.assertEqual(names, ['01012345678', '01012345678-2'])

    def test_admin_sees_and_edits_the_schedule_and_teacher_sees_name_only(self):
        self._book()
        self.client.post(reverse('student_signup'), self._form())
        st = Student.objects.get(status='new')
        U = get_user_model()
        admin = U.objects.create_superuser('adm_su', 'as@example.com', 'x-Pass-12345')
        self.client.force_login(admin)
        page = self.client.get(reverse('student_detail', args=[st.id])).content.decode()
        self.assertIn('السبت، الاثنين', page)
        t_user = U.objects.create_user('t_su', password='x-Pass-12345')
        teacher = Teacher.objects.create(name='أ. تسجيل', user=t_user)
        data = {'country': st.country_id, 'teacher': teacher.id, 'name': st.name, 'age': '9', 'guardian_phone': st.guardian_phone,
                'lessons_count': '8', 'subscription_fee': '0', 'month': st.month, 'payment_status': 'pending',
                'status': 'active', 'enrollment_type': 'new', 'acquisition_source': 'website', 'notes': '',
                'preferred_days': ['sun', 'tue'], 'preferred_time': '19:00', 'time_zone': 'Asia/Riyadh', 'lesson_minutes': '60'}
        self.client.post(reverse('edit_student', args=[st.id]), data)
        st.refresh_from_db()
        self.assertEqual((st.teacher_id, st.status, st.preferred_day_keys(), st.lesson_minutes), (teacher.id, 'active', ['sun', 'tue'], 60))
        self.client.force_login(t_user)
        page = self.client.get(reverse('teacher_portal_home')).content.decode()
        self.assertIn('يوسف', page)
        self.assertNotIn('966501234567', page)


    def _book_in(self, lang, phone):
        contact, thanks = {'en': ('en_contact', 'en_thank_you'), 'fr': ('fr_contact', 'fr_thank_you')}[lang]
        r = self.client.post(reverse(contact), {
            'name': 'Umm Yusuf', 'country': 'United Kingdom', 'gender': 'male', 'phone': phone, 'notes': '',
        })
        self.assertRedirects(r, reverse(thanks), fetch_redirect_response=False)
        from accounts.models import TrialBooking
        return TrialBooking.objects.latest('id'), reverse(thanks)

    def test_english_and_french_bookings_can_open_an_account(self):
        for lang, phone, signup, words in (
            ('en', '+447700900123', 'en_student_signup', ('Complete your registration', 'Saturday', 'Open my account')),
            ('fr', '+33612345678', 'fr_student_signup', ('Finalisez votre inscription', 'Samedi', 'Ouvrir mon compte')),
        ):
            with self.subTest(lang=lang):
                self.client.logout()
                booking, thanks = self._book_in(lang, phone)
                page = self.client.get(thanks).content.decode()
                self.assertIn(reverse(signup), page)
                form = self.client.get(reverse(signup))
                self.assertEqual(form.status_code, 200)
                for w in words:
                    self.assertContains(form, w)
                self.assertNotContains(form, 'اسم الطالب')
                r = self.client.post(reverse(signup), self._form(days=[], student_name='Yusuf'))
                self.assertContains(r, {'en': 'Pick at least one day', 'fr': 'Choisissez au moins un jour'}[lang])
                r = self.client.post(reverse(signup), self._form(student_name='Yusuf', tz='Europe/London'))
                self.assertRedirects(r, reverse('student_portal_home'), fetch_redirect_response=False)
                st = Student.objects.get(trial_booking_id=booking.pk)
                self.assertEqual((st.name, st.status, st.preferred_day_keys()), ('Yusuf', 'new', ['sat', 'mon']))
                self.assertEqual(st.package_name, 'البداية النورانية')  # اسم البرنامج بالعربي للإدارة
                self.assertEqual(st.portal_language, lang)
                booking.refresh_from_db()
                self.assertIn({'en': 'الموقع الإنجليزي', 'fr': 'الموقع الفرنساوي'}[lang], booking.notes)

    def test_english_signup_without_a_booking_goes_to_the_english_form(self):
        self.assertEqual(self.client.get(reverse('en_student_signup'))['Location'], reverse('en_contact'))
        self.assertEqual(self.client.get(reverse('fr_student_signup'))['Location'], reverse('fr_contact'))


class FooterTests(TestCase):
    def test_footer_is_grouped_and_keeps_every_link(self):
        page = self.client.get(reverse('about')).content.decode()
        foot = page[page.index('<footer class="site-footer">'):page.index('</footer>')]
        self.assertEqual(foot.count('class="fgroup"'), 5)
        for name in ('privacy', 'terms', 'editorial_policy', 'portal_login', 'kids_worksheets', 'quran_tasmee',
                     'tajweed_course', 'free_tools', 'careers:list', 'site_index', 'fr_home', 'en_home'):
            self.assertIn(f'href="{reverse(name)}"', foot, name)
        for url, groups in (('/en/', 4), ('/fr/', 3)):
            page = self.client.get(url).content.decode()
            foot = page[page.index('<footer class="site-footer">'):page.index('</footer>')]
            self.assertEqual(foot.count('class="fgroup"'), groups, url)

class CardLayoutTests(TestCase):
    """كل نص الصفحات جوه كروت، والباقات كارت لكل باقة، ومفيش قوس قزح"""

    def test_cardify_splits_on_top_level_headings_only(self):
        from core.cardify import cardify
        html = str(cardify('<p>مقدمة</p><h2 id="a">أ</h2><p>1</p><div><h2>جوه</h2></div><h2>ب</h2><ul><li>2</li></ul>'))
        self.assertEqual(html.count('<section class="pcard'), 3)
        self.assertIn('<section class="pcard pcard-intro"><p>مقدمة</p></section>', html)
        self.assertIn('<div><h2>جوه</h2></div><', html)
        self.assertEqual(str(cardify('')), '')

    def test_content_pages_use_cards(self):
        for url in ('/about/', '/online-quran/saudi-arabia/', '/contact/', '/level-test/', '/quality-standards/', '/en/about/'):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertContains(r, 'class="pcard', msg_prefix=url)

    def test_programme_cards(self):
        for url in (reverse('pricing'), '/en/pricing/', '/fr/programmes/'):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            body = r.content.decode()
            self.assertIn('pk-card', body, url)
            self.assertNotIn('plan-side', body, url)
            self.assertEqual(body.count('data-price-ask'), 1, url)  # الملخص مرة واحدة فوق بس

    def test_no_rainbow(self):
        for url in ('/', reverse('pricing'), '/about/'):
            self.assertNotIn('🌈', self.client.get(url).content.decode(), url)
        from pathlib import Path
        from django.conf import settings
        css = (Path(settings.BASE_DIR) / 'static/css/site.css').read_text(encoding='utf-8')
        self.assertNotIn('🌈', css)


class StudentPortalLanguageTests(TestCase):
    """البوابة بلغة الطالب: اللي سجّل من الموقع الإنجليزي/الفرنساوي بيشوفها بلغته، والباقي عربي زي ما هو"""

    def setUp(self):
        import datetime
        U = get_user_model()
        self.country = Country.objects.create(name='لغات')
        self.t_user = U.objects.create_user('t_lang', password='x-Pass-12345')
        self.teacher = Teacher.objects.create(name='أ. لغات', user=self.t_user)
        self.s_user = U.objects.create_user('s_lang', password='x-Pass-12345')
        self.student = Student.objects.create(
            country=self.country, teacher=self.teacher, name='Yusuf', month='x', user=self.s_user,
            preferred_days='sat,mon', preferred_time=datetime.time(18, 30), lesson_minutes=40)

    def _as(self, lang):
        self.student.portal_language = lang
        self.student.save()
        self.client.force_login(self.s_user)

    def test_arabic_student_sees_the_arabic_portal(self):
        self._as('ar')
        page = self.client.get(reverse('student_portal_home')).content.decode()
        self.assertIn('<html lang="ar" dir="rtl">', page)
        self.assertIn('واجباتي', page)
        self.assertIn('السبت، الاثنين', page)
        self.assertNotIn('jsi18n', page)

    def test_english_student_sees_the_english_portal(self):
        self._as('en')
        page = self.client.get(reverse('student_portal_home')).content.decode()
        self.assertIn('<html lang="en" dir="ltr">', page)
        for text in ('My homework', 'Welcome, Yusuf', 'Your teacher:', 'Saturday, Monday', 'at 6:30 PM', '40-minute class',
                     'Quran Sprout', reverse('student_portal_jsi18n')):
            self.assertIn(text, page, text)
        self.assertNotIn('واجباتي', page)
        js = self.client.get(reverse('student_portal_jsi18n')).content.decode()
        self.assertIn('Round %s / %s', js)
        for url in (reverse('learning_student_list'), reverse('learning_student_listen'), reverse('learning_student_games'),
                    reverse('learning_student_achievements'), reverse('student_chat')):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertContains(r, 'lang="en"')
        self.assertContains(self.client.get(reverse('learning_student_achievements')), 'First recording')
        self.assertContains(self.client.get(reverse('student_chat')), 'Write a message...')

    def test_french_student_sees_the_french_portal(self):
        self._as('fr')
        page = self.client.get(reverse('student_portal_home')).content.decode()
        for text in ('lang="fr"', 'Mes devoirs', 'Bienvenue, Yusuf', 'samedi, lundi', 'à 18h30', 'Pousse du Coran'):
            self.assertIn(text, page, text)
        self.assertIn('Manche %s / %s', self.client.get(reverse('student_portal_jsi18n')).content.decode())

    def test_language_stays_inside_the_portal(self):
        self._as('en')
        # الموقع العام وصفحات المعلمة بيفضلوا عربي حتى لو الطالب الإنجليزي فاتح حسابه
        self.assertContains(self.client.get(reverse('about')), 'lang="ar"')
        self.client.force_login(self.t_user)
        self.assertContains(self.client.get(reverse('teacher_portal_home')), 'Yusuf')
        self.assertNotContains(self.client.get(reverse('teacher_portal_home')), 'lang="en"')

    def test_chat_errors_come_back_in_the_student_language(self):
        self._as('en')
        from chat.models import Conversation
        conv, _ = Conversation.objects.get_or_create(student=self.student)
        r = self.client.post(reverse('chat_send', args=[conv.id]), {'text': 'call me 01012345678'},
                             HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertIn('Message not sent', r.json().get('warning', ''))

    def test_admin_changes_the_language_and_reminders_follow_it(self):
        from core.lesson_reminders import _message
        self._as('fr')
        lesson = Lesson(student=self.student, teacher=self.teacher, scheduled_at=timezone.now())
        title, body = _message(lesson, 1, 60)
        self.assertIn('Rappel', title)
        self.assertIn('1 heure', body)
        self.student.portal_language = 'ar'
        self.assertIn('تذكير', _message(lesson, 1, 60)[0])

    def test_english_and_french_login_pages(self):
        r = self.client.get(reverse('en_portal_login'))
        self.assertContains(r, 'Log in')
        self.assertNotContains(r, 'name="as" value="teacher"')
        r = self.client.post(reverse('en_portal_login'), {'username': 's_lang', 'password': 'wrong'})
        self.assertContains(r, 'Wrong username or password.')
        r = self.client.post(reverse('fr_portal_login'), {'username': 's_lang', 'password': 'x-Pass-12345'})
        self.assertEqual(r['Location'], reverse('student_portal_home'))
        self.student.portal_language = 'fr'
        self.student.save()
        self.assertEqual(self.client.get(reverse('student_logout'))['Location'], reverse('fr_portal_login'))
        # الصفحة العربي زي ما هي
        self.assertContains(self.client.get(reverse('portal_login')), 'name="as" value="teacher"')


class SeoAnswersTests(TestCase):
    """صوت أمثلة التجويد، صفحة السورة الشاملة، «الآية دي في أنهي سورة؟»، وعناوين Para"""

    def test_example_words_are_located_exactly(self):
        from learning import quran
        self.assertEqual(quran.locate_example('نُوحِيهَآ'), (11, 49))
        self.assertIsNone(quran.locate_example('خَوۡفٍۭ'))  # مثال الإقلاب مايتلخبطش مع «خَوۡفٌ عَلَيۡهِمۡ»
        self.assertEqual(quran.locate_example('فبأي آلاء ربكما تكذبان'), (55, 13))
        self.assertIsNone(quran.locate_example('كلام مش من القرآن خالص'))

    def test_example_buttons_in_article_html(self):
        from core.templatetags.content_tags import ayah_audio
        html = str(ayah_audio('<p>مثل ﴿قَالَ﴾ و﴿قَالَ﴾</p><h2>عن ﴿نُوحِيهَآ﴾</h2>'
                              '<p>﴿وَلَقَدۡ يَسَّرۡنَا ٱلۡقُرۡءَانَ لِلذِّكۡرِ فَهَلۡ مِن مُّدَّكِرٖ﴾ [القمر: 17]</p>'))
        self.assertEqual(html.count('class="ayah-play ex"'), 1)   # مرة واحدة لكل مثال، ومش جوه العنوان
        self.assertIn('002030.mp3', html)
        self.assertNotIn('011049.mp3', html)
        self.assertEqual(html.count('class="ayah-play"'), 1)      # الآية اللي ليها مرجع ليها زرارها العادي
        self.assertIn('054017.mp3', html)

    def test_surah_page_answers_common_questions(self):
        page = self.client.get('/quran/36/').content.decode()
        for text in ('معلومات عن سورة يس', 'كم عدد آيات سورة يس؟', 'عدد آيات سورة يس 83 آية', '"FAQPage"',
                     'لا، ليس في سورة يس موضع سجدة', 'من الجزء 22 إلى الجزء 23', 'من صفحة 440 إلى صفحة 445'):
            self.assertIn(text, page, text)
        self.assertIn('سجدة تلاوة في الآية 19', self.client.get('/quran/96/').content.decode())
        self.assertIn('في صفحة 1', self.client.get('/quran/1/').content.decode())

    def test_ayah_page_says_which_surah(self):
        page = self.client.get('/quran/54/17/').content.decode()
        self.assertIn('في أي سورة آية «', page)
        self.assertIn('تتكرر 4 مرات', page)
        self.assertIn('سورة القمر: الآيات 17، 22، 32، 40', page)
        from learning import quran
        self.assertEqual(quran.where_label(55, 13)['times_ar'], '31 مرة')
        self.assertEqual(quran.where_label(54, 17, 'en')['places'], ['Surah Al-Qamar (54): verses 17, 22, 32, 40'])

    def test_para_titles_and_direct_answers(self):
        from blog.models import Post
        p = Post.objects.filter(slug='juz-6-of-the-quran-summary-english').first()
        if p:
            self.assertEqual(p.serp_title, 'Juz 6 (Para 6) of the Quran: Summary, Themes and Key Verses')
        q = Post.objects.filter(slug='surah-al-qamar-full-tafsir-english').first()
        if q:
            self.assertIn('Which surah repeats the verse', q.content)
            self.assertLessEqual(len(q.meta_description), 160)


class TopPagesSeoTests(TestCase):
    """تقرير «فرص الصفحة الأولى» (ديسمبر 2026): عناوين أقصر، وإجابة مباشرة، وروابط داخلية، وجداول تجويد للمشاركة،
    وروابط صفحات البرامج بكلمات البحث بتاعتها"""

    def test_short_titles_and_direct_answers(self):
        from blog.models import Post
        p = Post.objects.get(slug='madd-types-tajweed')
        self.assertEqual(p.serp_title, 'أنواع المدود في التجويد بالأمثلة وعدد حركات كل نوع')
        self.assertTrue(p.content.startswith('> **الجواب المختصر:**'))
        self.assertIn('/tajweed-charts/#madd', p.content)
        r = self.client.get('/blog/madd-types-tajweed/')
        self.assertContains(r, '<title>أنواع المدود في التجويد بالأمثلة وعدد حركات كل نوع</title>', html=False)
        self.assertContains(r, '<blockquote><strong>الجواب المختصر:</strong>')
        for slug in ('why-yunus-called-dhun-nun', 'maliyah-halak', 'between-anfal-and-tawbah', 'rawm-ishmam-waqf-guide'):
            self.assertLessEqual(len(Post.objects.get(slug=slug).serp_title), 62, slug)
            linked = Post.objects.filter(content__contains=f'/blog/{slug}/').exclude(slug=slug).count()
            self.assertGreaterEqual(linked, 4, slug)

    def test_tajweed_charts_page(self):
        r = self.client.get('/tajweed-charts/')
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, 'charts/tajweed-charts-alagme')
        for k in ('madd', 'noon', 'meem'):
            self.assertContains(r, f'charts/tajweed-{k}')
        self.assertIn('https://alagme.com/tajweed-charts/</loc>', self.client.get('/sitemap.xml').content.decode())
        self.assertContains(self.client.get('/free-tools/'), '/tajweed-charts/')

    def test_program_pages_get_keyword_links(self):
        r = self.client.get('/')
        self.assertContains(r, 'href="/programs/nourania/">تحفيظ القرآن للأطفال أونلاين ←</a>')
        from blog.cta import TOPICS
        self.assertIn('تحفيظ القرآن للأطفال أونلاين', TOPICS['kids']['ar'][2])
        self.assertIn('تعليم التجويد أونلاين', TOPICS['tajweed']['ar'][2])


class WeeklyContent20261211Tests(TestCase):
    def test_new_articles_published_and_linked(self):
        from blog.models import Post
        pairs = {
            'yabsut-bastah-sin-sad-hafs': ('daf-surat-ar-rum-hafs', 'qiraa-riwaya-tariq-difference'),
            'tafsir-and-tawil-difference': ('tafsir-ar-razi-introduction', 'adwa-al-bayan-introduction'),
        }
        for slug, sources in pairs.items():
            self.assertEqual(Post.objects.get(slug=slug).status, 'published', slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200, slug)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class WeeklyContent20261213Tests(TestCase):
    def test_safir_article_published_linked_and_question_redirects(self):
        from blog.models import Post
        slug = 'safir-letters-sad-zay-sin'
        self.assertEqual(Post.objects.get(slug=slug).status, 'published')
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        for src in ('pronouncing-kaf-correctly', 'istila-and-istifal-letters'):
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        u = get_user_model().objects.create_user('qs', 'qs@example.com', 'x')
        cat = QuestionCategory.objects.create(name='تجويد', slug='tajweed-safir')
        q = 'ما-هي-حروف-الصفير-وكيف-أنطقها-بدون-مبالغة'
        PublicQuestion.objects.create(title='ما هي حروف الصفير؟', slug=q, question_text='x', category=cat, status='approved')
        r = self.client.get(f'/questions/question/{q}/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], f'/blog/{slug}/')


class WeeklyContent20261217Tests(TestCase):
    def test_idgham_kamil_naqis_article_published_linked_and_question_redirects(self):
        from blog.models import Post
        slug = 'idgham-kamil-and-naqis'
        self.assertEqual(Post.objects.get(slug=slug).status, 'published')
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        for src in ('idgham-with-and-without-ghunnah', 'idgham-mutaqaribayn'):
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        cat = QuestionCategory.objects.create(name='تجويد', slug='tajweed-idgham')
        q = 'ما-الفرق-بين-الإدغام-الكامل-والإدغام-الناقص'
        PublicQuestion.objects.create(title='ما الفرق بين الإدغام الكامل والناقص؟', slug=q, question_text='x', category=cat, status='approved')
        r = self.client.get(f'/questions/question/{q}/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], f'/blog/{slug}/')

    def test_shidda_rakhawa_article_published_linked_and_question_redirects(self):
        from blog.models import Post
        slug = 'shidda-rakhawa-letters'
        self.assertEqual(Post.objects.get(slug=slug).status, 'published')
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        for src in ('qalqalah-rules', 'pronouncing-kaf-correctly'):
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        cat = QuestionCategory.objects.create(name='تجويد', slug='tajweed-shidda')
        q = 'ما-معنى-الشدة-والرخاوة-والتوسط-في-صفات-الحروف'
        PublicQuestion.objects.create(title='ما معنى الشدة والرخاوة؟', slug=q, question_text='x', category=cat, status='approved')
        r = self.client.get(f'/questions/question/{q}/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], f'/blog/{slug}/')


class WeeklyContent20261218Tests(TestCase):
    def test_new_articles_published_and_linked(self):
        from blog.models import Post
        pairs = {
            'la-tamanna-yusuf-ishmam-hafs': ('four-sakt-positions-hafs', 'izhar-yasin-nun-hafs'),
            'sab-al-mathani-meaning': ('umm-al-kitab-meaning', 'tafsir-surat-al-hijr-kamila'),
        }
        for slug, sources in pairs.items():
            self.assertEqual(Post.objects.get(slug=slug).status, 'published', slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200, slug)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

class WeeklyContent20261219Tests(TestCase):
    def test_makki_madani_article_published_linked_and_redirected(self):
        from blog.models import Post
        from qna.models import PublicQuestion, QuestionCategory
        slug = 'makki-and-madani-surahs'
        post = Post.objects.get(slug=slug)
        self.assertEqual(post.status, 'published')
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        self.assertIn('86 سورة مكية', post.content)
        for src in ('languages-in-the-quran', 'number-of-quran-verses-6236'):
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        cat = QuestionCategory.objects.create(name='علوم القرآن', slug='quran-sciences-makki')
        q = 'كم-عدد-السور-المكية-والمدنية-في-القرآن'
        PublicQuestion.objects.create(title='كم عدد السور المكية والمدنية؟', slug=q, question_text='x', category=cat, status='approved')
        r = self.client.get(f'/questions/question/{q}/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], f'/blog/{slug}/')

class WeeklyContent20261220Tests(TestCase):
    def test_only_woman_named_article_published_linked_and_redirected(self):
        from blog.models import Post
        from qna.models import PublicQuestion, QuestionCategory
        slug = 'only-woman-named-in-the-quran'
        post = Post.objects.get(slug=slug)
        self.assertEqual(post.status, 'published')
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        self.assertIn('34 مرة في 31 آية', post.content)
        self.assertIn('أسئلة شائعة', post.content)
        for src in ('tafsir-surat-maryam-kamila', 'surat-maryam-for-kids'):
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        cat = QuestionCategory.objects.create(name='قصص القرآن', slug='quran-stories-maryam')
        for i, q in enumerate(('ما-المرأة-الوحيدة-التي-ذكر-اسمها-في-القرآن',
                               'لماذا-ذكرت-مريم-باسمها-في-القرآن-دون-غيرها-من-النساء')):
            PublicQuestion.objects.create(title=f'سؤال {i}', slug=q, question_text='x', category=cat, status='approved')
            r = self.client.get(f'/questions/question/{q}/')
            self.assertEqual(r.status_code, 301)
            self.assertEqual(r['Location'], f'/blog/{slug}/')

class ArticleUpgrades20261220Tests(TestCase):
    def test_upgraded_articles_have_new_faq_and_links(self):
        from blog.models import Post, SearchRevision
        faq = {
            'tafsir-ayah-rabbi-inni-lima-anzalta-ilayya-faqir': '## أسئلة شائعة عن دعاء «رب إني لما أنزلت إلي من خير فقير»',
            'tafsir-surat-abasa-kamila': '## أسئلة شائعة عن تفسير سورة عبس',
            'tafsir-surat-al-alaq-kamila': '## أسئلة شائعة عن تفسير سورة العلق',
        }
        for slug, heading in faq.items():
            post = Post.objects.get(slug=slug)
            self.assertEqual(post.status, 'published')
            self.assertIn(heading, post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            rev = SearchRevision.objects.filter(post=post).first()
            if rev:  # الوصف المنشور لجوجل (تجربة 0179) مايتغيرش مع تحديث المحتوى
                self.assertEqual(post.meta_description, rev.description)
        self.assertEqual(SearchRevision.objects.filter(post__slug__in=faq).count(), 3)
        self.assertIn('/quran/28/tajweed/', Post.objects.get(slug='tafsir-ayah-rabbi-inni-lima-anzalta-ilayya-faqir').content)
        self.assertIn('/quran/80/tajweed/', Post.objects.get(slug='tafsir-surat-abasa-kamila').content)
        alaq = Post.objects.get(slug='tafsir-surat-al-alaq-kamila').content
        self.assertIn('/quran/96/tajweed/', alaq)
        self.assertIn('**الإقلاب**: في «لنسفعًا بالناصية»', alaq)
        self.assertNotIn('في «لنسفعًا» إخفاء النون الساكنة', alaq)
        for src, target in (('musa-in-the-quran', 'tafsir-ayah-rabbi-inni-lima-anzalta-ilayya-faqir'),
                            ('faqir-and-miskin-difference', 'tafsir-ayah-rabbi-inni-lima-anzalta-ilayya-faqir'),
                            ('tafsir-surat-an-naziat-kamila', 'tafsir-surat-abasa-kamila'),
                            ('first-revelation-story', 'tafsir-surat-al-alaq-kamila')):
            self.assertIn(f'/blog/{target}/', Post.objects.get(slug=src).content, src)


class WeeklyContent20261221Tests(TestCase):
    def test_dhal_zay_dha_article_published_linked_and_redirected(self):
        from blog.models import Post
        from qna.models import PublicQuestion, QuestionCategory
        slug = 'dhal-zay-dha-difference'
        post = Post.objects.get(slug=slug)
        self.assertEqual(post.status, 'published')
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        self.assertIn('مَحۡظُورًا', post.content)
        self.assertIn('أسئلة شائعة', post.content)
        self.assertIn('/contact/', post.content)
        for src in ('safir-letters-sad-zay-sin', 'shidda-rakhawa-letters'):
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        cat = QuestionCategory.objects.create(name='مخارج الحروف', slug='makharij-dhal-zay')
        q = 'الفرق-بين-الذال-والزاي-والظاء-في-القراءة'
        PublicQuestion.objects.create(title='سؤال', slug=q, question_text='x', category=cat, status='approved')
        r = self.client.get(f'/questions/question/{q}/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], f'/blog/{slug}/')

class EmbedAndLinkToUsTests(TestCase):
    def test_embed_pages_frameable_and_noindex(self):
        for tool in ('khatma', 'hifz'):
            for q in ('', '?lang=en'):
                r = self.client.get(f'/embed/{tool}/{q}')
                self.assertEqual(r.status_code, 200)
                self.assertNotIn('X-Frame-Options', r.headers)
                self.assertIn('noindex', r.headers['X-Robots-Tag'])
                self.assertContains(r, 'quran/')
        self.assertEqual(self.client.get('/embed/nope/').status_code, 404)
        from core.views_embed import TOOLS
        for tool in TOOLS.values():
            for lang in ('ar', 'en'):
                self.assertEqual(self.client.get(tool[lang]['full']).status_code, 200, tool[lang]['full'])

    def test_link_to_us_pages_have_code_and_are_indexable(self):
        for url in ('/link-to-us/', '/en/link-to-us/'):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200)
            self.assertContains(r, '/embed/khatma/')
            self.assertContains(r, '&lt;iframe')
            self.assertNotIn('noindex', r.headers.get('X-Robots-Tag', ''))


class QuestionAmpTests(TestCase):
    def test_expanded_question_has_amp_with_ads_and_amphtml_link(self):
        from qna.models import PublicQuestion
        q = PublicQuestion.objects.select_related('official_answer').get(slug='كيف-أقرأ-هؤلاء-وكم-أمد-فيها')
        self.assertTrue(q.is_indexable)
        page = self.client.get(f'/questions/question/{q.slug}/')
        self.assertContains(page, 'rel="amphtml"')
        amp = self.client.get(f'/questions/question/{q.slug}/amp/')
        self.assertEqual(amp.status_code, 200)
        self.assertContains(amp, '<html amp')
        self.assertContains(amp, 'rel="canonical"')
        self.assertContains(amp, 'amp-auto-ads')
        self.assertNotContains(amp, '<script>')

    def test_short_answer_question_amp_redirects_to_page(self):
        from qna.models import PublicQuestion
        q = PublicQuestion.objects.select_related('official_answer').filter(status='approved', official_answer__isnull=False).first()
        q.official_answer.answer_text = 'قصيرة.'
        q.official_answer.save()
        r = self.client.get(f'/questions/question/{q.slug}/amp/')
        self.assertEqual(r.status_code, 302)
        self.assertNotContains(self.client.get(f'/questions/question/{q.slug}/'), 'rel="amphtml"')


class HookTitleMigrationTests(TestCase):
    def test_titles_fit_and_cover_their_query(self):
        import importlib
        from core import ctr_optimizer
        m = importlib.import_module('core.migrations.0029_hook_title_tests')
        for slug, query, title in m.TESTS:
            self.assertLessEqual(len(title), 60, slug)
            self.assertTrue(ctr_optimizer.query_covered(query, title), slug)


class RamadanEmbedTests(TestCase):
    """عدّاد رمضان وجدول الختمة: أداة تتحط في أي موقع، وكودها فيه رابط لصفحة رمضان"""

    def test_widget_and_code(self):
        r = self.client.get('/embed/ramadan/')
        self.assertContains(r, 'عدّاد رمضان وجدول الختمة')
        self.assertContains(r, '2027-02-08')
        self.assertEqual(r['X-Robots-Tag'], 'noindex, follow')
        self.assertContains(self.client.get('/embed/ramadan/?lang=en'), 'Ramadan Countdown')
        page = self.client.get('/link-to-us/')
        self.assertContains(page, 'https://alagme.com/embed/ramadan/')
        self.assertContains(page, '&lt;a href=&quot;https://alagme.com/ramadan/&quot;&gt;')



class ArticleUpgrades20261221Tests(TestCase):
    def test_upgraded_articles_have_new_faq_table_and_links(self):
        from blog.models import Post, SearchRevision
        faq = {
            'hafs-and-warsh-differences': '## أسئلة شائعة عن الفرق بين حفص وورش',
            'tafsir-surat-al-muzzammil-kamila': '## أسئلة شائعة عن تفسير سورة المزمل',
            'shuba-and-hafs-differences': '## أسئلة شائعة عن رواية شعبة عن عاصم',
        }
        for slug, heading in faq.items():
            post = Post.objects.get(slug=slug)
            self.assertEqual(post.status, 'published')
            self.assertIn(heading, post.content, slug)
            self.assertIn('**الجواب المختصر:**', post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            rev = SearchRevision.objects.filter(post=post).first()
            if rev:  # الوصف المنشور لجوجل في تجربة شغالة مايتغيرش مع تحديث المحتوى
                self.assertEqual(post.meta_description, rev.description)
        muz = Post.objects.get(slug='tafsir-surat-al-muzzammil-kamila').content
        self.assertIn('/quran/73/tajweed/', muz)
        self.assertIn('## أحكام التجويد في سورة المزمل', muz)
        self.assertIn('## الفروق بين حفص وورش في جدول', Post.objects.get(slug='hafs-and-warsh-differences').content)
        shuba = Post.objects.get(slug='shuba-and-hafs-differences').content
        self.assertIn('«البِيوت»', shuba)
        self.assertNotIn('في بعض هذه المواضع', shuba)
        links = {
            'naql-harakat-al-hamz': '/blog/hafs-and-warsh-differences/',
            'tafsir-ayah-nashiat-al-layl': '/blog/tafsir-surat-al-muzzammil-kamila/',
            'four-sakt-positions-hafs': '/blog/shuba-and-hafs-differences/',
        }
        for slug, href in links.items():
            self.assertIn(href, Post.objects.get(slug=slug).content, slug)


class WeeklyContent20261222Tests(TestCase):
    def test_hunafa_and_sabbih_articles_published_and_linked(self):
        from blog.models import Post
        from learning import quran
        cases = {
            'tafsir-ayah-wa-ma-umiru-illa-liyabudu-allah': (
                dict(quran.verses(98))[5], ('tafsir-surat-al-bayyina-kamila', 'tafsir-ayah-inna-ibrahima-kana-umma')),
            'tafsir-ayah-sabbih-isma-rabbika-al-ala': (
                dict(quran.verses(87))[1], ('tafsir-surat-al-ala-kamila', 'reciting-quran-in-ruku-sujud')),
        }
        for slug, (ayah, sources) in cases.items():
            post = Post.objects.get(slug=slug)
            self.assertEqual(post.status, 'published')
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            self.assertIn(ayah, post.content)
            self.assertIn('أسئلة شائعة', post.content)
            self.assertIn('/contact/', post.content)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class ArticleUpgrades20261222Tests(TestCase):
    def test_upgraded_tafsir_articles_have_new_faq_and_links(self):
        from blog.models import Post, SearchRevision
        faq = {
            'tafsir-surat-al-buruj-kamila': ('## أسئلة شائعة عن تفسير سورة البروج', '/quran/85/tajweed/'),
            'tafsir-surat-al-jinn-kamila': ('## أسئلة شائعة عن تفسير سورة الجن', '/quran/72/tajweed/'),
            'tafsir-surat-al-kawthar-kamila': ('## أسئلة شائعة عن تفسير سورة الكوثر', '/quran/108/tajweed/'),
        }
        for slug, (heading, tajweed) in faq.items():
            post = Post.objects.get(slug=slug)
            self.assertEqual(post.status, 'published')
            self.assertIn(heading, post.content, slug)
            self.assertIn(tajweed, post.content, slug)
            self.assertIn('| الآي', post.content, slug)  # جدول الملخص
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            rev = SearchRevision.objects.filter(post=post).first()
            if rev:  # الوصف المنشور لجوجل مايتغيرش مع تحديث المحتوى
                self.assertEqual(post.meta_description, rev.description)
        self.assertIn('[الجن: 24]', Post.objects.get(slug='tafsir-surat-al-jinn-kamila').content)  # الآية اللي كانت ناقصة
        links = {
            'tafsir-surat-al-buruj-kamila': ['ghulam-and-king-story-for-kids', 'tafsir-surat-at-tariq-kamila'],
            'tafsir-surat-al-jinn-kamila': ['tafsir-ayah-wa-allawi-istaqamu-ala-at-tariqa'],
            'tafsir-surat-al-kawthar-kamila': ['tafsir-surat-al-maun-kamila', 'tafsir-surat-al-kafirun-kamila'],
        }
        for slug, sources in links.items():
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class UpgradedAnswersDec22Tests(TestCase):
    """إجابات اتحسنت لكلمات البحث: كل واحدة فيها عنوانها الجديد"""

    def test_upgraded_answers_have_new_headings(self):
        cases = {
            'كم-حركة-أمد-المد-العارض-للسكون-في-آخر-الآية': '## المد العارض للسكون كم حركة؟ جدول المقادير',
            'ما-الفرق-بين-مد-البدل-في-آمنوا-والمد-المتصل-في-جاء': '## ما نوع المد في كلمة آمنوا؟',
            'كيف-أقف-على-الكلمة-المنتهية-بتاء-مربوطة': '## كيف تُنطق التاء المربوطة عند الوقف عليها بالسكون؟',
            'كيف-أعرف-إن-كانت-الراء-مفخمة-أم-مرققة-بسرعة': '### «ارجعي»: الراء مفخمة أم مرققة؟',
            'هل-المد-في-يا-أيها-منفصل-أم-متصل': '## تحليل «يا أيها الذين آمنوا» كاملة',
        }
        for slug, heading in cases.items():
            q = PublicQuestion.objects.get(slug=slug)
            self.assertIn(heading, q.official_answer.answer_text, slug)
            self.assertTrue(q.is_indexable, slug)


class WeeklyContent20261223Tests(TestCase):
    def test_nothing_like_unto_him_article_published_and_linked(self):
        from blog.models import Post
        slug = 'there-is-nothing-like-unto-him-quran-42-11'
        post = Post.objects.get(slug=slug, status='published')
        self.assertIn('## Frequently asked questions', post.content)
        self.assertIn('(Quran 42:11)', post.content)
        self.assertIn('/quran/42/tajweed/', post.content)
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        for src in ('surah-ash-shura-full-tafsir-english', 'quran-verses-explained-english-index'):
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        r = self.client.get('/blog/laysa-kamithlihi-shay-meaning-english/')
        self.assertEqual(r.status_code, 301)
        self.assertTrue(r['Location'].endswith(f'/blog/{slug}/'), r['Location'])


class ArticleUpgrades20261223Tests(TestCase):
    def test_upgraded_articles_have_new_faq_tables_and_links(self):
        from blog.models import Post, SearchRevision
        faq = {
            'surah-al-baqarah-hifz-plan': ('## أسئلة شائعة عن خطة حفظ سورة البقرة', '/quran/2/hifz/'),
            'surat-adh-dhariyat-for-kids': ('## أسئلة شائعة عن سورة الذاريات للأطفال', '/quran/51/hifz/'),
            'tafsir-surat-ad-dukhan-kamila': ('## أسئلة شائعة عن تفسير سورة الدخان', '/quran/44/tajweed/'),
        }
        for slug, (heading, link) in faq.items():
            post = Post.objects.get(slug=slug)
            self.assertEqual(post.status, 'published')
            self.assertIn(heading, post.content, slug)
            self.assertIn(link, post.content, slug)
            self.assertIn('| الآي', post.content, slug)  # جدول الملخص
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            rev = SearchRevision.objects.filter(post=post).first()
            if rev:  # الوصف المنشور لجوجل مايتغيرش مع تحديث المحتوى
                self.assertEqual(post.meta_description, rev.description)
        self.assertIn('جدول حفظ سورة البقرة في شهر', Post.objects.get(slug='surah-al-baqarah-hifz-plan').content)
        self.assertIn('[الذاريات: 31-34]', Post.objects.get(slug='surat-adh-dhariyat-for-kids').content)
        self.assertIn('[الدخان: 1-59]', Post.objects.get(slug='tafsir-surat-ad-dukhan-kamila').content)
        links = {
            'surah-al-baqarah-hifz-plan': ['tafsir-surat-al-baqarah-kamila'],
            'surat-adh-dhariyat-for-kids': ['tafsir-surat-adh-dhariyat-kamila', 'surat-at-tur-for-kids'],
            'tafsir-surat-ad-dukhan-kamila': ['tafsir-surat-az-zukhruf-kamila', 'tafsir-surat-al-jathiyah-kamila'],
        }
        for slug, sources in links.items():
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class WeeklyContent20261224Tests(TestCase):
    def test_new_verse_articles_published_and_linked(self):
        from blog.models import Post
        cases = {
            'quran-easy-for-remembrance-54-17': (
                '## Frequently asked questions', '(Quran 54:17)', '/quran/54/tajweed/',
                ['surah-al-qamar-full-tafsir-english', 'quran-verses-explained-english-index']),
            'tafsir-ayah-mathal-alladhina-ittakhadhu-awliya': (
                '## أسئلة شائعة', '[العنكبوت: 41]', '/quran/29/tajweed/',
                ['tafsir-surat-al-ankabut-kamila', 'spider-in-the-quran']),
        }
        for slug, (faq, ref, tajweed, sources) in cases.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertIn(faq, post.content, slug)
            self.assertIn(ref, post.content, slug)
            self.assertIn(tajweed, post.content, slug)
            self.assertIn('/contact/', post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        fixed = Post.objects.get(slug='tafsir-ayah-walaqad-yassarna-al-quran-lidh-dhikr').content
        self.assertNotIn('والقاف الساكنة **قلقلة صغرى**', fixed)


class EveningContent20261224Tests(TestCase):
    def test_for_you_is_your_religion_article_published_and_linked(self):
        from blog.models import Post
        slug = 'for-you-is-your-religion-quran-109-6'
        post = Post.objects.get(slug=slug, status='published')
        self.assertIn('## Frequently asked questions', post.content)
        self.assertIn('(Quran 109:6)', post.content)
        self.assertIn('/quran/109/tajweed/', post.content)
        self.assertIn('/contact/', post.content)
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        for src in ['surah-al-kafirun-full-tafsir-english', 'surah-al-kafirun-for-kids-english',
                    'quran-verses-explained-english-index']:
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class ArticleUpgrades20261225Tests(TestCase):
    def test_upgraded_articles_have_new_faq_tables_and_links(self):
        from blog.models import Post, SearchRevision
        cases = {
            'surahs-ending-with-ra': (
                ['### كم عدد السور التي تنتهي بحرف الراء؟', '## رابعًا: السور التي ينتهي اسمها بحرف الراء'],
                '| صيغة السؤال |', '/quran/54/tajweed/', ['tafsir-surat-al-qamar-kamila']),
            'surahs-named-after-prophets': (
                ['## ما السورة التي جاءت فيها قصة نبي كاملة في موضع واحد؟',
                 '### أليست سورة نوح كلها عن نوح؟ فلماذا لا تكون هي الجواب؟'],
                '| السؤال | الجواب |', '/blog/surat-yusuf-for-kids/', ['tafsir-surat-yusuf-kamila']),
            'surah-al-bayyinah-full-tafsir-english': (
                ['## Surah Al-Bayyinah in English: All 8 Verses',
                 '### Where can I read Surah Al-Bayyinah in English?'],
                '| Verse | Transliteration | English meaning |', '/quran/98/tajweed/',
                ['surah-az-zalzalah-full-tafsir-english']),
        }
        for slug, (headings, table, link, sources) in cases.items():
            post = Post.objects.get(slug=slug, status='published')
            for h in headings:
                self.assertIn(h, post.content, slug)
            self.assertIn(table, post.content, slug)
            self.assertIn(link, post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            rev = SearchRevision.objects.filter(post=post).first()
            if rev:  # الوصف المنشور لجوجل مايتغيرش مع تحديث المحتوى
                self.assertEqual(post.meta_description, rev.description)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
        ra = Post.objects.get(slug='surahs-ending-with-ra').content
        self.assertNotIn('لا. سورة ###', ra)  # سؤال شائع كان مكسور
        self.assertNotIn('كلها تقريبًا بحرف الراء', Post.objects.get(slug='tafsir-surat-al-qamar-kamila').content)


class WeeklyContent20261225Tests(TestCase):
    def test_hafs_special_word_articles_published_and_linked(self):
        from blog.models import Post
        cases = {
            'majreha-hud-imala-hafs': ('[هود: 41]', '/quran/11/tajweed/',
                                       ['imala-and-taqlil-in-qiraat', 'tafsir-surat-hud-kamila']),
            'aajamiyy-fussilat-tasheel-hafs': ('[فصلت: 44]', '/quran/41/tajweed/',
                                               ['two-hamzas-in-qiraat', 'madd-al-farq-aalthakarayn']),
        }
        for slug, (ref, tajweed, sources) in cases.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, 'tajweed')
            self.assertIn('## أسئلة شائعة', post.content, slug)
            self.assertIn(ref, post.content, slug)
            self.assertIn(tajweed, post.content, slug)
            self.assertIn('/contact/', post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)


class WeeklyContent20261226Tests(TestCase):
    def test_sirat_and_atoms_weight_articles_published_and_linked(self):
        from blog.models import Post
        cases = {
            'ihdina-as-sirat-al-mustaqim-tafsir': ('quran-life', '## أسئلة شائعة', '[الفاتحة: 6-7]', '/quran/1/tajweed/',
                                                   ['tafsir-surat-al-fatiha-kamila', 'common-mistakes-surat-al-fatiha']),
            'atoms-weight-of-good-quran-99-7-8': ('english', '## Frequently asked questions', '(Quran 99:7-8)',
                                                  '/quran/99/tajweed/',
                                                  ['surah-az-zalzalah-full-tafsir-english',
                                                   'quran-verses-explained-english-index']),
        }
        for slug, (cat, faq, ref, tajweed, sources) in cases.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, cat)
            self.assertIn(faq, post.content, slug)
            self.assertIn(ref, post.content, slug)
            self.assertIn(tajweed, post.content, slug)
            self.assertIn('/contact/', post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_sirat_question_and_old_slug_redirect_to_new_article(self):
        import json
        from pathlib import Path
        from django.conf import settings
        base = Path(settings.BASE_DIR) / 'content_seed'
        q = json.loads((base / 'question_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(q['ما-معنى-الصراط-المستقيم-في-سورة-الفاتحة-وما-أقوال-المفسرين-فيه'],
                         'ihdina-as-sirat-al-mustaqim-tafsir')
        m = json.loads((base / 'merged_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(m['tafsir-ayah-ihdina-as-sirat-al-mustaqim'], 'ihdina-as-sirat-al-mustaqim-tafsir')


class EveningContent20261226Tests(TestCase):
    def test_ikhfa_comparison_article_published_and_linked(self):
        from blog.models import Post
        slug = 'ikhfa-haqiqi-vs-ikhfa-shafawi'
        post = Post.objects.get(slug=slug, status='published')
        self.assertEqual(post.category.slug, 'tajweed')
        for text in ('## أسئلة شائعة', '## جدول المقارنة بين الإخفاء الحقيقي والإخفاء الشفوي', '[الفيل: 4]',
                     '/quran/105/tajweed/', '/contact/'):
            self.assertIn(text, post.content)
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        for src in ('noon-sakinah-tanween-rules', 'meem-sakinah-rules'):
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_ikhfa_question_redirects_to_article(self):
        import json
        from pathlib import Path
        from django.conf import settings
        q = json.loads((Path(settings.BASE_DIR) / 'content_seed' / 'question_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(q['ما-الفرق-بين-الإخفاء-الحقيقي-والإخفاء-الشفوي'], 'ikhfa-haqiqi-vs-ikhfa-shafawi')


class UpgradedAnswersDec27Tests(TestCase):
    """إجابات اتحسنت لكلمات البحث (27 ديسمبر): كل واحدة فيها عنوانها الجديد"""

    def test_upgraded_answers_have_new_headings(self):
        cases = {
            'ما-الفرق-بين-الصفر-المستدير-والصفر-المستطيل-فوق-الحروف-في-المصحف': '## الفرق بين الصفر المستدير وعلامة السكون',
            'متى-أفخم-اللام-في-لفظ-الجلالة-الله-ومتى-أرققها': '## متى تفخم اللام ومتى ترقق في رواية حفص؟',
            'ما-الفرق-بين-الإظهار-الحلقي-والإظهار-الشفوي': '## أوجه التشابه بين الإظهار الحلقي والإظهار الشفوي',
            'كيف-أقرأ-لا-تأمنا-في-سورة-يوسف': '## كيف تقرأ «لا تأمنا على يوسف»؟ الوجهان لحفص',
            'لماذا-تفخم-الراء-في-مرصادا-وترقق-في-مرفقا': '## حكم الراء في كلمة «لبالمرصاد»',
        }
        for slug, heading in cases.items():
            q = PublicQuestion.objects.get(slug=slug)
            self.assertIn(heading, q.official_answer.answer_text, slug)
            self.assertTrue(q.is_indexable, slug)


class WeeklyContent20261227Tests(TestCase):
    def test_amana_ar_rasul_article_published_and_linked(self):
        from blog.models import Post
        slug = 'amana-ar-rasul-khawatim-al-baqarah-tafsir'
        post = Post.objects.get(slug=slug, status='published')
        self.assertEqual(post.category.slug, 'quran-life')
        for text in ('## أسئلة شائعة', '## الجواب المختصر', '[البقرة: 285]', '[البقرة: 286]', '/quran/2/tajweed/',
                     '/contact/'):
            self.assertIn(text, post.content)
        self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
        for src in ('tafsir-surat-al-baqarah-kamila', 'tafsir-ayah-udkhulu-fis-silmi-kaffa'):
            self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)

    def test_khawatim_question_and_old_slugs_redirect_to_article(self):
        import json
        from pathlib import Path
        from django.conf import settings
        base = Path(settings.BASE_DIR) / 'content_seed'
        q = json.loads((base / 'question_redirects.json').read_text(encoding='utf-8'))
        self.assertEqual(q['ما-فضل-آخر-آيتين-من-سورة-البقرة'], 'amana-ar-rasul-khawatim-al-baqarah-tafsir')
        m = json.loads((base / 'merged_redirects.json').read_text(encoding='utf-8'))
        for old in ('tafsir-ayah-amana-ar-rasul', 'tafsir-ayah-la-yukallifu-allahu-nafsan'):
            self.assertEqual(m[old], 'amana-ar-rasul-khawatim-al-baqarah-tafsir')


class SerpOverrideAndWriterTests(TestCase):
    """عنوان/وصف جوجل لأي صفحة، وتجارب محسّن نسبة النقر على الأسئلة والصفحات الرئيسية"""

    def _perf(self, path, ctr, pos, impr=400, queries='اذكار النوم مع عداد (215)'):
        from urllib.parse import quote
        from core.models import GscPagePerformance
        GscPagePerformance.objects.update_or_create(url='https://alagme.com' + quote(path), defaults=dict(
            impressions=impr, clicks=int(impr * ctr / 100), ctr=ctr, position=pos, opportunity=10,
            top_queries=queries))

    def _age(self, days):
        from datetime import timedelta
        from django.utils import timezone
        from core.models import SerpTitleTest
        SerpTitleTest.objects.filter(status='active').update(started_at=timezone.now() - timedelta(days=days))

    def test_override_replaces_title_and_description(self):
        from core.models import SerpOverride
        SerpOverride.objects.create(path='/adhkar/sleep/', title='عنوان تجربة لأذكار النوم مع عداد',
                                    description='وصف تجربة لأذكار النوم مع عداد إلكتروني يحسب لك كل ذكر، مكتوبة كاملة من القرآن والسنة الصحيحة.')
        r = self.client.get('/adhkar/sleep/')
        self.assertContains(r, '<title>عنوان تجربة لأذكار النوم مع عداد')
        self.assertContains(r, 'content="وصف تجربة لأذكار النوم مع عداد')
        SerpOverride.objects.all().delete()
        r = self.client.get('/adhkar/sleep/')
        self.assertNotContains(r, 'عنوان تجربة')
        self.assertContains(r, '<title>أذكار النوم مع عداد')

    def test_question_gets_auto_title_test_and_reverts(self):
        from datetime import timedelta
        from django.utils import timezone
        from qna.models import PublicQuestion
        from core import ctr_optimizer
        from core.models import SerpOverride, SerpTitleTest
        q = PublicQuestion.objects.create(visitor_name='زائر', title='ما حكم قراءة القرآن من الهاتف بدون وضوء؟',
                                          question_text='سؤال', status='approved', slug='phone-wudu')
        PublicQuestion.objects.filter(pk=q.pk).update(updated_at=timezone.now() - timedelta(days=60))
        path = '/questions/question/phone-wudu/'
        self._perf(path, 0.3, 6.5, queries='مس المصحف للحائض والجنب (120)، وضوء (10)')
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None, entries=[]), 1)
        t = SerpTitleTest.objects.get()
        self.assertEqual((t.path, t.post_id), (path, None))
        self.assertTrue(SerpOverride.objects.get(path=path).title.startswith('مس المصحف للحائض والجنب'))
        self.assertContains(self.client.get(path), '<title>' + SerpOverride.objects.get(path=path).title)
        self._age(29)
        self._perf(path, 0.3, 6.5)
        self.assertEqual(ctr_optimizer.evaluate(write=lambda *_: None), 1)
        self.assertEqual(SerpTitleTest.objects.get().status, 'reverted')
        self.assertFalse(SerpOverride.objects.filter(path=path).exists())

    def test_writer_test_on_tool_page_then_retest_restores_kept_version(self):
        from datetime import timedelta
        from django.utils import timezone
        from core import ctr_optimizer
        from core.models import SerpOverride, SerpTitleTest
        path = '/adhkar/sleep/'
        desc = 'أذكار النوم مع عداد إلكتروني: آية الكرسي والمعوذات وخواتيم البقرة، اضغط على الذكر والعداد يحسب لك.'
        first = [{'path': path, 'title': 'أذكار النوم مع عداد: مكتوبة كاملة من القرآن والسنة', 'description': desc,
                  'query': 'اذكار النوم مع عداد'}]
        self._perf(path, 0.2, 8.4)
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None, entries=first), 1)
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None, entries=first), 0)  # تجربة شغالة
        self.assertEqual(SerpOverride.objects.get(path=path).description, desc)
        self._age(29)
        self._perf(path, 2.5, 8.0)
        ctr_optimizer.evaluate(write=lambda *_: None)
        self.assertEqual(SerpTitleTest.objects.get().status, 'kept')
        second = [{'path': path, 'title': 'أذكار النوم بالعداد: اضغط والعداد يحسب لك', 'query': 'اذكار النوم بالعداد'}]
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None, entries=second), 0)  # بدري
        SerpTitleTest.objects.update(decided_at=timezone.now() - timedelta(days=15))
        self.assertEqual(ctr_optimizer.start_tests(write=lambda *_: None, entries=first + second), 1)
        self.assertEqual(SerpOverride.objects.get(path=path).title, second[0]['title'])
        self._age(29)
        self._perf(path, 1.0, 8.0)
        ctr_optimizer.evaluate(write=lambda *_: None)
        o = SerpOverride.objects.get(path=path)
        self.assertEqual((o.title, o.description), (first[0]['title'], desc))

    def test_position_gain_with_more_clicks_counts_as_better(self):
        from core.ctr_optimizer import better
        self.assertTrue(better(1.0, 9.0, 1.2, 6.5))
        self.assertFalse(better(1.0, 9.0, 0.9, 6.5))
        self.assertFalse(better(2.0, 8.0, 2.0, 8.0))

    def test_writer_file_entries_are_valid(self):
        from django.urls import resolve
        from core import ctr_optimizer
        entries = ctr_optimizer.writer_entries()
        seen = set()
        for e in entries:
            clean = ctr_optimizer.clean_writer_entry(e)
            self.assertTrue(clean, e)
            resolve(clean[0])
            key = (clean[0], clean[1], clean[2])
            self.assertNotIn(key, seen)
            seen.add(key)


class DisplayAdUnitTests(TestCase):
    """وحدة العرض «جديد» (8891448381): وحدة واحدة في كل صفحة عليها إعلانات. بانر رفيع تحت عنوان صفحات القراءة
    والأدوات والوظائف، وبعد المحتوى في صفحات الحجز والتعريف والصفحات التفاعلية واليدوية، ومش موجودة في الصفحات المقفولة"""
    slot = 'data-ad-slot="8891448381"'

    def page(self, path):
        r = self.client.get(path, follow=True)
        self.assertEqual(r.status_code, 200, path)
        return r.content.decode()

    def test_slot_is_the_new_unit(self):
        from django.conf import settings
        self.assertEqual(settings.ADSENSE_SLOTS['display'], '8891448381')

    def test_banner_right_under_page_title(self):
        from learning import adhkar
        for path in ('/quran/36/', '/quran/khatma/', '/quran/hifz-plan/', '/questions/', '/blog/', '/jobs/',
                     '/jobs/video-editor/', '/jobs/quran-teacher/', '/free-tools/', '/en/blog/', '/videos/', '/adhkar/'):
            with self.subTest(path=path):
                html = self.page(path)
                self.assertEqual(html.count(self.slot), 1)
                i = html.index(self.slot)
                head = html.index('class="page-head"')
                self.assertLess(head, i)
                self.assertEqual(html.count('class="ad-slot ad-top"'), 1)
                self.assertGreater(html.index('class="ad-slot ad-top"'), html.index('</header>', head))
                self.assertLess(i, html.index('</main>'))
                self.assertNotIn('data-full-width-responsive="true"', html)
                self.assertEqual(html.count('adsbygoogle.js'), 1)  # المكتبة مرة واحدة في الصفحة
        job = self.page('/jobs/video-editor/')
        self.assertLess(job.index(self.slot), job.index('<form'))  # بره فورم التقديم

    def test_after_content_on_booking_interactive_and_manual_pages(self):
        from learning import adhkar
        for path in ('/', '/pricing/', '/about/', '/en/', '/adhkar/tasbeeh/', '/questions/ask/',
                     f'/adhkar/{adhkar.SLUG_ORDER[0]}/', '/kids/surahs/'):
            with self.subTest(path=path):
                html = self.page(path)
                self.assertEqual(html.count(self.slot), 1)
                self.assertNotIn('ad-slot ad-top', html)
                i = html.index(self.slot)
                main_end = html.index('</main>')
                self.assertLess(i, main_end)
                self.assertNotIn('<section', html[i:main_end])  # بعد كل أقسام الصفحة

    def test_no_unit_where_ads_are_off(self):
        for path in ('/contact/', '/login/', '/jobs/video-editor/done/'):
            with self.subTest(path=path):
                self.assertNotIn(self.slot, self.client.get(path, follow=True).content.decode())
        missing = self.client.get('/blog/no-such-article-here/')
        self.assertEqual(missing.status_code, 404)
        self.assertNotIn(self.slot, missing.content.decode())
        self.assertNotIn('adsbygoogle', missing.content.decode())

    def test_banner_goes_after_article_cover(self):
        from core.templatetags.content_tags import _after_page_head
        head = '<header class="page-head"><div class="container"><h1>t</h1><header>x</header></div></header>'
        cover = '\n<div class="container"><figure class="article-cover" style="margin-bottom:0;"><img src="a.jpg"></figure></div>'
        self.assertEqual(_after_page_head(head + '<p>x</p>'), len(head))
        self.assertEqual(_after_page_head(head + cover + '<p>x</p>'), len(head + cover))
        self.assertIsNone(_after_page_head('<section><h1>t</h1></section>'))

    def test_amp_pages_carry_the_unit_inside_the_text(self):
        u = get_user_model().objects.create_user('amp-d', 'amp-d@example.com', 'x')
        Post.objects.create(title='مقال', slug='amp-display', author=u, status='published',
                            content=''.join(f'## عنوان {i}\n\n{"كلام مفيد عن القرآن والتجويد. " * 60}\n\n' for i in range(6)))
        amp = self.client.get('/blog/amp-display/amp/').content.decode()
        self.assertEqual(amp.count(self.slot), 1)
        self.assertIn('data-auto-format="rspv"', amp)
        self.assertLess(amp.index('<h1>'), amp.index(self.slot))
        self.assertLess(amp.index(self.slot), amp.index('</article>'))
        self.assertLess(amp.index(self.slot), amp.rindex('<h2'))  # في نص المقال مش في آخره
        self.assertEqual(amp.count('data-ad-slot="8338579341"'), 1)
        question = _question_with_answer('\n\n'.join(f'## عنوان {i}\n\n{"راجع ما حفظته كل يوم. " * 20}' for i in range(4)))
        qamp = self.client.get(question.get_absolute_url() + 'amp/').content.decode()
        self.assertEqual(qamp.count(self.slot), 1)
        self.assertLess(qamp.index(self.slot), qamp.index('</article>'))


class InvalidTrafficGuardTests(TestCase):
    """حماية أدسنس: فريق الموقع من غير إعلانات، ومقاسات شاشة البوت بتستنى تفاعل حقيقي"""

    def test_staff_never_get_ads(self):
        self.assertContains(self.client.get('/blog/'), 'adsbygoogle.js', count=1)
        u = get_user_model().objects.create_user('boss-ads', 'boss-ads@example.com', 'x', is_staff=True)
        self.client.force_login(u)
        for path in ('/blog/', '/quran/36/', '/jobs/'):
            self.assertNotContains(self.client.get(path), 'adsbygoogle', msg_prefix=path)

    def test_bot_screen_waits_for_interaction(self):
        html = self.client.get('/blog/').content.decode()
        self.assertIn("'375x812'", html)
        self.assertIn('isTrusted', html)


class WeeklyContent20270101Tests(TestCase):
    def test_new_articles_published_and_linked(self):
        from blog.models import Post
        cases = {
            'alif-lam-mim-allah-al-imran-hafs': ('tajweed', '[آل عمران: 1-2]',
                                                 ('iltiqa-as-sakinayn-tajweed', 'tajweed-applied-shura-opening')),
            'kulla-yawmin-huwa-fi-shan-tafsir': ('quran-life', '[الرحمن: 29]',
                                                 ('tafsir-surat-ar-rahman-kamila',
                                                  'tafsir-ayah-fabiayyi-ala-i-rabbikuma')),
        }
        for slug, (cat, ref, sources) in cases.items():
            post = Post.objects.get(slug=slug, status='published')
            self.assertEqual(post.category.slug, cat)
            for text in ('## أسئلة شائعة', '## الجواب المختصر', ref, '/contact/'):
                self.assertIn(text, post.content, slug)
            self.assertEqual(self.client.get(f'/blog/{slug}/').status_code, 200)
            for src in sources:
                self.assertIn(f'/blog/{slug}/', Post.objects.get(slug=src).content, src)
