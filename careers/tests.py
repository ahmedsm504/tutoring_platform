import io

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.core.cache import cache

from .models import Application, ApplicationFile, FormQuestion, JobOpening


def _answer(q):
    t = q.qtype
    if t == 'text':
        return 'فاطمة أحمد محمد' if q.role == 'name' else 'ليسانس دراسات إسلامية'
    if t == 'number':
        return '٢٦' if q.role == 'age' else str(max(q.min_value or 0, 3))
    if t == 'phone':
        return '01012345678'
    if t in ('radio', 'select', 'yesno', 'suggest'):
        return q.required_answer or q.choice_list()[0]
    if t == 'checkboxes':
        return q.choice_list()[0]
    if t == 'textarea':
        return 'أبدأ الحلقة بالمراجعة ثم التصحيح ثم شرح حكم تجويدي ثم الحفظ الجديد بالتلقين ثم الواجب والتقرير لولي الأمر بانتظام.'
    if t == 'agree':
        return 'on'
    return None


@override_settings(SECURE_SSL_REDIRECT=False)
class CareersTests(TestCase):
    def setUp(self):
        cache.clear()
        self.job = JobOpening.objects.get(slug='quran-teacher')

    def _payload(self, job, skip=None):
        data = {}
        for q in job.questions.filter(is_active=True):
            if q.key == skip:
                continue
            if q.qtype == 'files':
                if q.required:
                    data[q.key] = SimpleUploadedFile('a.jpg', b'\xff\xd8\xff\xe0' + b'0' * 500, content_type='image/jpeg')
            elif q.qtype == 'audio':
                data[q.key] = SimpleUploadedFile('rec', b'\x1aE\xdf\xa3' + b'0' * 500, content_type='audio/webm;codecs=opus')
            else:
                v = _answer(q)
                if v is not None:
                    data[q.key] = v
        return data

    def test_seeded_jobs_and_pages(self):
        self.assertEqual(set(JobOpening.objects.values_list('slug', flat=True)), {
            'quran-teacher', 'quran-supervisor', 'quran-teacher-english', 'arabic-teacher-non-native',
            'islamic-content-writer', 'video-content-creator', 'video-editor', 'social-media-specialist',
            'community-moderator', 'customer-service'})
        r = self.client.get('/jobs/')
        self.assertContains(r, 'معلمة قرآن كريم وتجويد أونلاين')
        self.assertContains(r, 'مشرفة حلقات قرآن')
        for slug in ('quran-teacher', 'quran-supervisor'):
            r = self.client.get(f'/jobs/{slug}/')
            self.assertEqual(r.status_code, 200)
            html = r.content.decode()
            self.assertIn('"@type": "JobPosting"', html)
            self.assertNotIn('noindex', html.split('</head>')[0])

    def test_no_pay_rates_on_job_pages(self):
        """الأسعار بتتحدد في المقابلة (ممكن تتغير أو النظام ميبقاش بالساعة)، فمفيش أي سعر في الصفحات ولا في بيانات جوجل"""
        from .views import job_posting
        pages = [self.client.get('/jobs/').content.decode()]
        for job in JobOpening.objects.all():
            self.assertNotIn('baseSalary', job_posting(job, f'https://alagme.com/jobs/{job.slug}/'))
            self.assertIn('ما المقابل المادي؟', job.faq)
            self.assertNotEqual(job.faq_list()[0][0], 'ما المقابل المادي؟')
            pages.append(self.client.get(f'/jobs/{job.slug}/').content.decode())
        for html in pages:
            for word in ('جنيه', 'سعر الساعة', 'الراتب', 'baseSalary'):
                self.assertNotIn(word, html)

    def test_pay_rate_migration_cleans_existing_texts(self):
        """النصوص القديمة اللي على الموقع (قبل التعديل) بتتنضف من السعر بس، والباقي زي ما هو"""
        import importlib

        from django.apps import apps
        mig = importlib.import_module('careers.migrations.0006_remove_pay_rates')
        job = self.job
        job.important_note = 'سعر الساعة 50 جنيهًا، وقابل للزيادة عند إثبات الكفاءة.'
        job.card_text = 'تعليم القرآن والتجويد للأطفال والكبار أونلاين من البيت. 50 جنيهًا للساعة قابلة للزيادة، وعقد سنة.'
        job.requirements += '\n💰 سعر الساعة 50 جنيهًا | قابل للزيادة عند إثبات الكفاءة.'
        job.faq = 'ما سعر الساعة؟ | سعر الساعة 50 جنيهًا.\n' + job.faq.replace(mig.FAQ_PAY + '\n', '')
        job.salary_value = 50
        job.save()
        q = FormQuestion.objects.filter(job=job, qtype='agree').exclude(policy_text='').last()
        q.policy_text = 'فتح الكاميرا، أن تكون المتقدمة خريجة، وسعر الساعة 50 جنيهًا قابلة للزيادة عند إثبات الكفاءة، مع توقيع عقد عمل.'
        q.save()
        mig.run(apps, None)
        job.refresh_from_db()
        q.refresh_from_db()
        self.assertEqual(job.important_note, '')
        self.assertIsNone(job.salary_value)
        self.assertEqual(job.card_text, 'تعليم القرآن والتجويد للأطفال والكبار أونلاين من البيت، بعقد عمل لمدة سنة قابل للتجديد.')
        self.assertEqual(q.policy_text, 'فتح الكاميرا، أن تكون المتقدمة خريجة، مع توقيع عقد عمل.')
        self.assertEqual(job.faq.count('ما المقابل المادي؟'), 1)
        self.assertTrue(job.faq.startswith('هل العمل من المنزل؟'))
        for f in ('requirements', 'faq', 'card_text', 'important_note'):
            self.assertNotIn('جنيه', getattr(job, f))
        self.assertIn('عقد عمل لمدة عام', job.requirements)

    def test_teacher_has_requested_questions(self):
        labels = ' | '.join(self.job.questions.values_list('label', flat=True))
        for s in ('صورة البطاقة', 'الشهادات', 'سورة الطلاق', 'الإدغام', 'السيرة الذاتية', 'الجنسية', 'المحافظة'):
            self.assertIn(s, labels)
        talaq = self.job.questions.get(qtype='audio', quran_ref='65:1-5')
        self.assertEqual([a for a, _ in talaq.quran_verses()], [1, 2, 3, 4, 5])

    def test_full_submission_saves_answers_and_private_files(self):
        r = self.client.post('/jobs/quran-teacher/', self._payload(self.job), HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(r.status_code, 200, r.content.decode())
        self.assertTrue(r.json()['ok'])
        app = Application.objects.get()
        self.assertEqual((app.name, app.phone, app.age, app.city), ('فاطمة أحمد محمد', '+201012345678', '26', 'القاهرة'))
        self.assertEqual(app.files.filter(mime='audio/webm').count(), 2)
        self.assertGreaterEqual(app.files.count(), 4)
        f = ApplicationFile.objects.filter(mime='audio/webm').first()
        self.assertEqual(self.client.get(f'/staff/job-files/{f.pk}/').status_code, 302)  # مش متاح للزوار
        admin = get_user_model().objects.create_superuser('boss', 'b@example.com', 'x-Strong-pass-1')
        self.client.force_login(admin)
        r = self.client.get(f'/staff/job-files/{f.pk}/')
        self.assertEqual((r.status_code, r['Content-Type']), (200, 'audio/webm'))
        r = self.client.get(f'/admin/careers/application/{app.pk}/change/')
        self.assertContains(r, '<audio')
        self.assertContains(r, 'سورة الطلاق')

    def test_files_uploaded_one_by_one_then_submitted(self):
        # الملفات بتترفع لوحدها (/upload/) والطلب بيتبعت بتوكناتها بس (عشان النت الضعيف على الموبايل)
        from .models import PendingUpload
        data = self._payload(self.job)
        for q in self.job.questions.filter(is_active=True, qtype__in=('files', 'audio')):
            if q.key not in data:
                continue
            f = data.pop(q.key)
            r = self.client.post('/jobs/quran-teacher/upload/', {'key': q.key, 'file': f}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
            self.assertEqual(r.status_code, 200, r.content.decode())
            data['up_' + q.key] = r.json()['token']
        r = self.client.post('/jobs/quran-teacher/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertTrue(r.json()['ok'], r.content.decode())
        app = Application.objects.get()
        self.assertEqual(app.files.filter(mime='audio/webm').count(), 2)
        self.assertEqual(PendingUpload.objects.count(), 0)
        bad = self.client.post('/jobs/quran-teacher/upload/', {'key': 'nope', 'file': SimpleUploadedFile('a.jpg', b'x')})
        self.assertEqual(bad.status_code, 400)

    def test_basic_conditions_block(self):
        data = self._payload(self.job)
        grad = self.job.questions.get(label='هل أنهيتِ الدراسة؟')
        data[grad.key] = 'لا'
        r = self.client.post('/jobs/quran-teacher/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(r.status_code, 400)
        self.assertIn('خريجة', r.json()['errors'][grad.key])
        self.assertFalse(Application.objects.exists())

    def test_missing_recording_and_experience(self):
        talaq = self.job.questions.get(quran_ref='65:1-5')
        years = self.job.questions.get(label='سنوات الخبرة أونلاين')
        data = self._payload(self.job, skip=talaq.key)
        data[years.key] = '0'
        r = self.client.post('/jobs/quran-teacher/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        errs = r.json()['errors']
        self.assertIn(talaq.key, errs)
        self.assertIn('سنة', errs[years.key])

    def test_admin_edits_change_the_form(self):
        q = FormQuestion.objects.create(job=self.job, step=self.job.steps.first(), order=99, qtype='radio',
                                        label='هل لديك خبرة في تعليم غير الناطقين بالعربية؟', choices='نعم\nلا')
        self.assertContains(self.client.get('/jobs/quran-teacher/'), 'غير الناطقين بالعربية')
        data = self._payload(self.job)
        data.pop(q.key)
        r = self.client.post('/jobs/quran-teacher/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertIn(q.key, r.json()['errors'])
        q.is_active = False
        q.save()
        self.assertNotContains(self.client.get('/jobs/quran-teacher/'), 'غير الناطقين بالعربية')

    def test_supervisor_submission(self):
        job = JobOpening.objects.get(slug='quran-supervisor')
        data = self._payload(job)
        for q in job.questions.filter(qtype='files', required=True):
            data[q.key] = SimpleUploadedFile('cv.pdf', b'%PDF-1.4' + b'0' * 300, content_type='application/pdf')
        r = self.client.post('/jobs/quran-supervisor/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertTrue(r.json()['ok'], r.content.decode())
        self.assertEqual(Application.objects.get().job, job)

    def test_inactive_job_hidden_and_sitemap(self):
        self.assertIn('/jobs/quran-supervisor/', self.client.get('/sitemap.xml').content.decode())
        JobOpening.objects.filter(slug='quran-supervisor').update(is_active=False)
        cache.clear()  # السايت ماب متخزن مؤقتًا
        self.assertEqual(self.client.get('/jobs/quran-supervisor/').status_code, 404)
        self.assertNotIn('/jobs/quran-supervisor/', self.client.get('/sitemap.xml').content.decode())

    def test_honeypot(self):
        r = self.client.post('/jobs/quran-teacher/', {'website': 'spam'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertTrue(r.json()['ok'])
        self.assertFalse(Application.objects.exists())


LONG = ('السلام عليكم ورحمة الله، أهلًا بحضرتك في مؤسسة العجمي. نعم عندنا معلمات متخصصات في تعليم الأطفال من سن صغيرة، '
        'ونبدأ بحلقة تجريبية مجانية تتعرفون فيها على المعلمة وطريقة الحلقة، وبعدها توضح المشرفة كل التفاصيل. ') * 4


@override_settings(SECURE_SSL_REDIRECT=False)
class MoreJobsTests(TestCase):
    """الوظائف الجديدة: معلمات (إنجليزي / عربي لغير العرب) + وظائف للجنسين بخطاب المذكر."""
    MIXED = ('islamic-content-writer', 'video-content-creator', 'video-editor', 'social-media-specialist',
             'community-moderator', 'customer-service')

    def setUp(self):
        cache.clear()

    def _payload(self, job):
        data = {}
        for q in job.questions.filter(is_active=True):
            if q.qtype == 'files':
                if q.required:
                    data[q.key] = SimpleUploadedFile('cv.pdf', b'%PDF-1.4 ' + b'0' * 500, content_type='application/pdf') \
                        if q.file_kind == 'docs' else SimpleUploadedFile('a.jpg', b'\xff\xd8\xff\xe0' + b'0' * 500, content_type='image/jpeg')
            elif q.qtype == 'audio':
                data[q.key] = SimpleUploadedFile('rec', b'\x1aE\xdf\xa3' + b'0' * 500, content_type='audio/webm;codecs=opus')
            elif q.qtype == 'textarea':
                data[q.key] = LONG
            else:
                v = _answer(q)
                if v is not None:
                    data[q.key] = v
        return data

    def test_all_pages_render_with_the_right_wording(self):
        r = self.client.get('/jobs/')
        for title in ('كاتب / كاتبة محتوى إسلامي', 'صانع / صانعة محتوى فيديو', 'مودريتور', 'خدمة عملاء واتساب',
                      'معلمة قرآن وتجويد بالإنجليزي', 'معلمة لغة عربية لغير الناطقين بها'):
            self.assertContains(r, title)
        self.assertContains(r, 'قدّم الآن')
        self.assertContains(r, 'قدّمي الآن')
        for job in JobOpening.objects.all():
            r = self.client.get(f'/jobs/{job.slug}/')
            self.assertEqual(r.status_code, 200, job.slug)
            html = r.content.decode()
            self.assertIn('"@type": "JobPosting"', html.replace('"@type":"JobPosting"', '"@type": "JobPosting"'))
            if job.slug in self.MIXED:
                self.assertEqual(job.audience, 'all')
                self.assertIn('ابدأ التقديم', html)
                self.assertIn('data-masc="1"', html)
                self.assertNotIn('ابدئي', html)
            else:
                self.assertEqual(job.audience, 'women')
                self.assertIn('ابدئي التقديم', html)
                self.assertNotIn('data-masc', html)
            for word in ('جنيه', 'ريال', 'دولار', 'ساعة الواحدة'):
                self.assertNotIn(word, job.requirements + job.faq + job.summary)  # من غير مرتبات على الصفحة

    def test_mixed_job_errors_are_masculine_and_teacher_errors_feminine(self):
        r = self.client.post('/jobs/customer-service/', {}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        errs = ' '.join(r.json()['errors'].values())
        self.assertIn('من فضلك اختر إجابة.', errs)
        self.assertIn('من فضلك وافق على حفظ بياناتك', errs)
        self.assertNotIn('اختاري', errs)
        r = self.client.post('/jobs/quran-teacher-english/', {}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertIn('من فضلك اختاري إجابة.', ' '.join(r.json()['errors'].values()))

    def test_submissions_for_new_jobs(self):
        from .models import Application
        for slug in ('customer-service', 'islamic-content-writer', 'video-content-creator', 'quran-teacher-english',
                     'arabic-teacher-non-native', 'community-moderator', 'video-editor', 'social-media-specialist'):
            cache.clear()
            job = JobOpening.objects.get(slug=slug)
            r = self.client.post(f'/jobs/{slug}/', self._payload(job), HTTP_X_REQUESTED_WITH='XMLHttpRequest')
            self.assertEqual(r.status_code, 200, (slug, r.content.decode()[:300]))
            app = Application.objects.filter(job=job).get()
            self.assertEqual((app.name, app.phone), ('فاطمة أحمد محمد', '+201012345678'))
        r = self.client.get('/jobs/customer-service/done/')
        self.assertContains(r, 'جزاك الله خيرًا على اهتمامك بالانضمام إلى فريقنا')
        self.assertContains(r, 'تأكد أن رقم الواتساب')

    def test_basic_conditions_block_mixed_jobs(self):
        job = JobOpening.objects.get(slug='customer-service')
        data = self._payload(job)
        hours = job.questions.get(label='هل يمكنك التفرغ 6 ساعات يوميًا؟')
        data[hours.key] = 'لا'
        months = job.questions.get(qtype='number', label__contains='شهور الخبرة')
        data[months.key] = '3'
        r = self.client.post('/jobs/customer-service/', data, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        errs = r.json()['errors']
        self.assertEqual(errs[hours.key], 'يشترط التفرغ 6 ساعات يوميًا.')
        self.assertIn('6 أشهر', errs[months.key])


class GoogleJobsIndexingTests(TestCase):
    """إبلاغ جوجل بصفحات الوظائف (Indexing API): الجديدة والمتعدلة، وشيل المقفولة."""

    class Fake:
        def __init__(self, status=200, body=None):
            self.calls, self.status, self.body = [], status, body or {}

        def post(self, url, json=None, timeout=None):
            self.calls.append(json)
            fake = self

            class R:
                status_code = fake.status

                def json(self):
                    return fake.body
                text = ''
            return R()

    def test_notifies_new_and_changed_jobs_then_removes_closed_ones(self):
        from datetime import timedelta
        from .google_jobs import sync
        s = self.Fake()
        n = sync(write=lambda *_: None, session=s)
        active = JobOpening.objects.filter(is_active=True).count()
        self.assertEqual(n, active)
        self.assertTrue(all(c['type'] == 'URL_UPDATED' for c in s.calls))
        self.assertIn({'url': 'https://alagme.com/jobs/video-editor/', 'type': 'URL_UPDATED'}, s.calls)
        self.assertFalse(JobOpening.objects.filter(is_active=True, google_indexed_at__isnull=True).exists())
        self.assertEqual(sync(write=lambda *_: None, session=self.Fake()), 0)  # مفيش جديد
        job = JobOpening.objects.get(slug='video-editor')
        job.card_text = 'وصف جديد'
        job.save()  # آخر تعديل بعد آخر إبلاغ → يتبلّغ تاني
        JobOpening.objects.filter(pk=job.pk).update(google_indexed_at=job.updated_at - timedelta(minutes=1))
        s = self.Fake()
        self.assertEqual(sync(write=lambda *_: None, session=s), 1)
        JobOpening.objects.filter(slug='customer-service').update(is_active=False)
        s = self.Fake()
        sync(write=lambda *_: None, session=s)
        self.assertEqual(s.calls, [{'url': 'https://alagme.com/jobs/customer-service/', 'type': 'URL_DELETED'}])
        self.assertIsNone(JobOpening.objects.get(slug='customer-service').google_indexed_at)

    def test_disabled_api_is_recorded_once_and_retried_later(self):
        from .google_jobs import sync
        s = self.Fake(403, {'error': {'message': 'Web Search Indexing API has not been used in project 1 before or it is disabled.'}})
        self.assertEqual(sync(write=lambda *_: None, session=s), 0)
        self.assertEqual(len(s.calls), 1)  # نفس الرد لكل الروابط: مفيش داعي نكمّل
        self.assertTrue(JobOpening.objects.filter(google_index_note__startswith='403').exists())
        self.assertFalse(JobOpening.objects.filter(google_indexed_at__isnull=False).exists())

    def test_command_without_key_does_not_break_deploy(self):
        from io import StringIO
        from django.core.management import call_command
        out = StringIO()
        call_command('google_index_jobs', stdout=out, stderr=out)
        self.assertIn('Google Jobs', out.getvalue())

    def test_jobs_sitemap_has_last_modified_dates(self):
        r = self.client.get('/sitemap-jobs.xml', secure=True)
        if r.status_code == 404:
            r = self.client.get('/sitemap.xml', secure=True)
        self.assertEqual(r.status_code, 200)
        from config.sitemaps import JobSitemap
        sm = JobSitemap()
        items = sm.items()
        self.assertIsNotNone(sm.lastmod(items[0]))
        self.assertIsNotNone(sm.lastmod(items[1]))

    def test_command_exports_status_only_when_it_changes(self):
        from io import StringIO
        from unittest import mock
        from django.core.management import call_command
        with mock.patch('careers.google_jobs._session', return_value=self.Fake()), \
                mock.patch('core.growth_export.safe_export') as exp:
            call_command('google_index_jobs', stdout=StringIO(), stderr=StringIO())
            self.assertEqual(exp.call_count, 1)
            call_command('google_index_jobs', stdout=StringIO(), stderr=StringIO())  # مفيش جديد
            self.assertEqual(exp.call_count, 1)
        from core.growth_export import build_stats
        jobs = {j['path']: j for j in build_stats()['google_jobs']}
        self.assertTrue(jobs['/jobs/video-editor/']['indexed_at'])
        self.assertTrue(jobs['/jobs/video-editor/']['google'].startswith('اتبلّغ جوجل'))
