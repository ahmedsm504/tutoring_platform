from datetime import date
import json
import shutil
import tempfile
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from core.models import Country, Student, Teacher, TeacherActivity

from . import quran, services
from .models import Homework, StudentActivity, Submission

User = get_user_model()
MEDIA = tempfile.mkdtemp()
SETTINGS = dict(SECURE_SSL_REDIRECT=False, CHAT_PUSH_SYNC=True, MEDIA_ROOT=MEDIA)


def audio(name='r.webm', size=4000, mime='audio/webm'):
    return SimpleUploadedFile(name, b'\x1aE\xdf\xa3' + b'0' * size, content_type=mime)


class QuranDataTests(TestCase):
    def test_index_and_counts(self):
        idx = quran.index()
        self.assertEqual(len(idx), 114)
        self.assertEqual(sum(s['count'] for s in idx), 6236)
        self.assertEqual(quran.surah_name(112), 'الإخلاص')
        self.assertEqual(len(quran.verses(2, 1, 5)), 5)
        self.assertEqual(quran.audio_url('Husary_128kbps', 18, 10), 'https://everyayah.com/data/Husary_128kbps/018010.mp3')

    def test_range_label(self):
        self.assertEqual(quran.range_label(78, 1, 40), 'سورة النبأ كاملة')
        self.assertIn('من الآية 1 إلى 5', quran.range_label(78, 1, 5))


@override_settings(**SETTINGS)
class PublicQuranTests(TestCase):
    def test_pages_public_and_indexed(self):
        r = self.client.get('/quran/')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, 'سورة الكهف')
        r = self.client.get('/quran/18/')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, 'data-a="110"')
        self.assertContains(r, 'rel="canonical" href="https://alagme.com/quran/18/"')
        self.assertContains(r, 'BreadcrumbList')
        self.assertEqual(self.client.get('/quran/115/').status_code, 404)

    def test_sitemap_has_surahs(self):
        r = self.client.get('/sitemap.xml')
        self.assertContains(r, '/quran/114/')
        self.assertContains(r, '/quran/tasmee/')


class TasmeeTests(TestCase):
    def test_engine_js_tests_pass(self):
        """محرك التسميع (static/js/tasmee.js): «والليل» بلامين تطابق «ٱلَّيۡل» في المصحف، وباقي الحالات"""
        import os
        import subprocess
        import unittest
        if not shutil.which('node'):
            raise unittest.SkipTest('node مش متسطب')
        from django.conf import settings
        r = subprocess.run(['node', os.path.join(settings.BASE_DIR, 'tools', 'js_tests', 'tasmee.test.js')],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_weekly_quiz_name_row_fits_phones(self):
        """خانة الاسم في مسابقة الجمعة كانت أعرض من شاشة الموبايل (الصفحة بتتحرك يمين وشمال)"""
        import os
        from django.conf import settings
        css = open(os.path.join(settings.BASE_DIR, 'static', 'css', 'weekly.css'), encoding='utf-8').read()
        self.assertIn('.wq-row input{flex:1 1 220px;min-width:0', css)

    def test_page_renders_tool_and_seo(self):
        r = self.client.get('/quran/tasmee/?s=67&from=1&to=5')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        # الرابط الأساسي من غير باراميترات عشان صفحة واحدة بس تتفهرس
        self.assertContains(r, 'rel="canonical" href="https://alagme.com/quran/tasmee/"')
        self.assertContains(r, 'id="tasmee"')
        self.assertContains(r, 'js/tasmee')
        self.assertContains(r, 'WebApplication')
        data = json.loads(r.content.decode().split('id="tm-index" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(len(data), 114)
        self.assertEqual(data[66], [67, 'الملك', 30])
        self.assertContains(r, 'ref=tasmee-page')

    def test_english_page(self):
        r = self.client.get('/en/quran/memorization-test/?s=67')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, '<html lang="en" dir="ltr">')
        self.assertContains(r, 'rel="canonical" href="https://alagme.com/en/quran/memorization-test/"')
        self.assertContains(r, 'hreflang="ar" href="https://alagme.com/quran/tasmee/"')
        self.assertContains(r, 'data-lang="en"')
        self.assertContains(r, 'id="tm-text" dir="rtl"')
        self.assertContains(r, 'ref=tasmee-en-page')
        data = json.loads(r.content.decode().split('id="tm-index" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(len(data), 114)
        self.assertEqual(data[66][0], 67)
        self.assertRegex(data[66][1], '^Al-Mulk')
        self.assertContains(self.client.get('/quran/tasmee/'), 'hreflang="en" href="https://alagme.com/en/quran/memorization-test/"')

    def test_entry_points_link_to_tool(self):
        self.assertContains(self.client.get('/quran/67/'), '/quran/tasmee/?s=67')
        self.assertContains(self.client.get('/quran/hifz-tracker/'), '/quran/tasmee/?s=114')
        self.assertContains(self.client.get('/quran/juz-amma-challenge/'), '/quran/tasmee/?s=114&amp;from=1&amp;to=6')
        self.assertContains(self.client.get('/quran/'), '/quran/tasmee/')


@override_settings(**SETTINGS)
class HomeworkTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        c = Country.objects.create(name='مصر')
        self.t_user = User.objects.create_user('t1', password='pass12345', user_type='teacher')
        self.teacher = Teacher.objects.create(name='فاطمة', user=self.t_user)
        self.t2_user = User.objects.create_user('t2', password='pass12345', user_type='teacher')
        self.teacher2 = Teacher.objects.create(name='مريم', user=self.t2_user)
        u = User(username='st1', user_type='student'); u._skip_student_profile = True; u.set_password('pass12345'); u.save()
        self.s_user = u
        self.student = Student.objects.create(country=c, teacher=self.teacher, name='أحمد', month='أكتوبر', user=u)
        u2 = User(username='st2', user_type='student'); u2._skip_student_profile = True; u2.set_password('pass12345'); u2.save()
        self.s2_user = u2
        self.student2 = Student.objects.create(country=c, teacher=self.teacher2, name='سارة', month='أكتوبر', user=u2)
        self.admin = User.objects.create_user('admin', password='pass12345', is_staff=True, is_superuser=True)

    def login(self, user):
        self.client.force_login(user)

    def make_hw(self, **kw):
        self.login(self.t_user)
        data = {'students': [self.student.pk], 'kind': 'memorize', 'surah': '78', 'ayah_from': '1', 'ayah_to': '5',
                'instructions': 'اسمع 3 مرات وسجّل', 'due_date': ''}
        data.update(kw)
        with mock.patch('accounts.notifications.send_user_notification') as push:
            r = self.client.post(reverse('learning_teacher_new'), data)
        self.push = push
        return r

    def test_teacher_creates_homework_and_student_notified(self):
        r = self.make_hw()
        hw = Homework.objects.get()
        self.assertRedirects(r, reverse('learning_teacher_detail', args=[hw.pk]), fetch_redirect_response=False)
        self.assertEqual(hw.title, 'حفظ جديد - سورة النبأ من الآية 1 إلى 5')
        self.assertEqual(len(hw.verses()), 5)
        self.push.assert_called_once()
        self.assertEqual(self.push.call_args[0][0], [self.s_user])

    def test_teacher_cannot_assign_other_teachers_student(self):
        self.make_hw(students=[self.student2.pk])
        self.assertFalse(Homework.objects.exists())

    def test_contact_info_in_instructions_blocked(self):
        self.make_hw(instructions='كلمني على 01012345678')
        self.assertFalse(Homework.objects.exists())
        self.assertTrue(TeacherActivity.objects.filter(kind='chat_flag').exists())

    def test_full_cycle_submit_review_points(self):
        self.make_hw()
        hw = Homework.objects.get()
        self.login(self.s_user)
        r = self.client.get(reverse('learning_student_homework', args=[hw.pk]))
        self.assertContains(r, 'سجّل بصوتك')
        self.assertContains(r, 'data-a="5"')
        # من غير صوت = مرفوض
        self.client.post(reverse('learning_student_homework', args=[hw.pk]), {'note': 'تمام'})
        self.assertFalse(Submission.objects.exists())
        # ملف مش صوت = مرفوض
        self.client.post(reverse('learning_student_homework', args=[hw.pk]),
                         {'audio': SimpleUploadedFile('x.exe', b'0' * 5000, content_type='application/octet-stream')})
        self.assertFalse(Submission.objects.exists())
        with mock.patch('accounts.notifications.send_user_notification') as push:
            self.client.post(reverse('learning_student_homework', args=[hw.pk]), {'audio': audio(), 'note': 'الآية الأخيرة صعبة'})
        sub = Submission.objects.get()
        self.assertEqual(push.call_args[0][0], [self.t_user])
        self.assertEqual(hw.status(), 'submitted')
        self.assertEqual(StudentActivity.total_points(self.student), services.POINTS_SUBMIT)
        # مينفعش يسلّم تاني وهو مستني
        self.client.post(reverse('learning_student_homework', args=[hw.pk]), {'audio': audio()})
        self.assertEqual(Submission.objects.count(), 1)
        # الملف محمي
        self.assertEqual(self.client.get(reverse('learning_audio', args=['sub', sub.pk])).status_code, 200)
        self.login(self.s2_user)
        self.assertEqual(self.client.get(reverse('learning_audio', args=['sub', sub.pk])).status_code, 404)
        self.login(self.t2_user)
        self.assertEqual(self.client.get(reverse('learning_teacher_detail', args=[hw.pk])).status_code, 404)
        # المعلمة: إعادة
        self.login(self.t_user)
        self.assertEqual(self.client.get(reverse('learning_audio', args=['sub', sub.pk])).status_code, 200)
        self.client.post(reverse('learning_teacher_detail', args=[hw.pk]), {'status': 'redo', 'stars': '5', 'feedback': 'انتبه للمد'})
        sub.refresh_from_db()
        self.assertEqual((sub.status, sub.stars), ('redo', None))
        self.assertEqual(Homework.objects.get().status(), 'redo')
        # الطالب يسلّم تاني والمعلمة تقبل بـ 4 نجوم
        self.login(self.s_user)
        self.client.post(reverse('learning_student_homework', args=[hw.pk]), {'audio': audio('r2.m4a', mime='audio/mp4')})
        self.login(self.t_user)
        with mock.patch('accounts.notifications.send_user_notification'):
            self.client.post(reverse('learning_teacher_detail', args=[hw.pk]), {'status': 'approved', 'stars': '4', 'feedback': 'ممتاز'})
        self.assertEqual(Homework.objects.get().status(), 'approved')
        self.assertEqual(StudentActivity.total_points(self.student), services.POINTS_SUBMIT + 4 * services.POINTS_PER_STAR)
        # الإدارة شايفة كل حاجة
        self.login(self.admin)
        self.assertContains(self.client.get(reverse('learning_admin_list')), 'أحمد')
        self.assertContains(self.client.get(reverse('learning_admin_detail', args=[hw.pk])), 'ممتاز')
        self.assertEqual(self.client.get(reverse('learning_audio', args=['sub', sub.pk])).status_code, 200)

    def test_teacher_feedback_with_phone_blocked(self):
        self.make_hw()
        hw = Homework.objects.get()
        Submission.objects.create(homework=hw, audio=audio(), audio_mime='audio/webm')
        self.login(self.t_user)
        self.client.post(reverse('learning_teacher_detail', args=[hw.pk]), {'status': 'approved', 'stars': '5', 'feedback': 'واتساب 0101 234 5678'})
        self.assertEqual(Submission.objects.get().status, 'submitted')

    def test_game_points_capped_daily(self):
        self.login(self.s_user)
        url = reverse('learning_api_score')
        total = 0
        for _ in range(10):
            r = self.client.post(url, json.dumps({'kind': 'game', 'points': 999, 'detail': 'arrange'}), content_type='application/json')
            total += r.json()['added']
        self.assertEqual(total, services.GAME_DAILY_CAP)
        r = self.client.post(url, json.dumps({'kind': 'listen', 'detail': '1:1:7'}), content_type='application/json')
        self.assertEqual(r.json()['added'], services.LISTEN_POINTS)
        self.assertEqual(StudentActivity.streak(self.student), 1)

    def test_student_pages_render(self):
        self.make_hw()
        self.login(self.s_user)
        for name in ['student_portal_home', 'learning_student_list', 'learning_student_listen',
                     'learning_student_games', 'learning_student_achievements']:
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 200, name)
            self.assertEqual(r['X-Robots-Tag'], 'noindex, nofollow')
        r = self.client.get(reverse('student_portal_home'))
        self.assertContains(r, 'آية اليوم')
        self.assertContains(r, 'واجباتي')

    def test_access_control(self):
        self.client.logout()
        self.assertRedirects(self.client.get(reverse('learning_student_games')), reverse('student_login'), fetch_redirect_response=False)
        self.login(self.s_user)
        self.assertEqual(self.client.get(reverse('learning_teacher_list')).status_code, 302)
        self.assertEqual(self.client.get(reverse('learning_admin_list')).status_code, 302)
        self.login(self.t_user)
        self.assertEqual(self.client.get(reverse('learning_teacher_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('learning_teacher_new')).status_code, 200)


@override_settings(SECURE_SSL_REDIRECT=False)
class PlannerTests(TestCase):
    """حاسبة ختم القرآن وخطة الحفظ (عربي + إنجليزي)"""

    def test_mushaf_data(self):
        from .mushaf import JUZ_FIRST, JUZ_START, PAGE_START
        self.assertEqual(len(PAGE_START), 604)
        self.assertEqual(PAGE_START[1], (2, 1))
        self.assertEqual(JUZ_START[1], 22)
        self.assertEqual(JUZ_START[29], 582)
        self.assertEqual(JUZ_FIRST[6], (5, 82))

    def test_ramadan_rows_follow_juz(self):
        from . import planner as P
        rows, weekly = P.khatma_rows(30)
        self.assertFalse(weekly)
        self.assertEqual(len(rows), 30)
        self.assertEqual((rows[0]['from'], rows[0]['to']), ((1, 1), (2, 141)))
        self.assertEqual((rows[6]['from'], rows[5]['to']), ((5, 82), (5, 81)))
        self.assertEqual(rows[-1]['to'], (114, 6))
        self.assertTrue(rows[-1]['khatma_done'])
        rows, _ = P.khatma_rows(30, 2)
        self.assertEqual([r['day'] for r in rows if r['khatma_done']], [15, 30])

    def test_other_plans_cover_whole_mushaf(self):
        from . import planner as P
        for days in (7, 20, 40, 90, 365):
            rows, _ = P.khatma_rows(days)
            self.assertEqual(sum(r['pages'] for r in rows), 604, days)
            self.assertEqual(rows[-1]['to'], (114, 6))
        h = P.hifz_rows(3)
        self.assertEqual(len(h), 36)
        self.assertEqual(sum(r['pages'] for r in h), 604)
        self.assertEqual(h[0]['runs'][0]['from'], (78, 1))  # البداية من جزء عمّ

    def test_pages_render_with_seo(self):
        from .views_planner import all_urls
        urls = all_urls()
        self.assertGreater(len(urls), 30)
        for u in urls:
            r = self.client.get(u)
            self.assertEqual(r.status_code, 200, u)
            html = r.content.decode()
            self.assertIn('"@type": "FAQPage"', html, u)
            self.assertIn('"@type": "WebApplication"', html, u)
            self.assertIn('hreflang="en"', html, u)
            self.assertIn('hreflang="ar"', html, u)
            self.assertNotIn('noindex', html, u)
        r = self.client.get('/quran/khatma/ramadan/')
        self.assertContains(r, 'جدول ختم القرآن في رمضان')
        self.assertContains(r, 'href="https://alagme.com/en/quran/khatam-planner/ramadan/"')
        self.assertContains(self.client.get('/en/quran/memorization-planner/1-year/'), 'Quran Memorization Plan in 1 Year')

    def test_unknown_preset_404(self):
        self.assertEqual(self.client.get('/quran/khatma/99-days/').status_code, 404)
        self.assertEqual(self.client.get('/en/quran/memorization-planner/9-years/').status_code, 404)

    def test_in_sitemap(self):
        xml = self.client.get('/sitemap.xml').content.decode()
        for u in ('/quran/khatma/', '/quran/khatma/ramadan/', '/quran/hifz-plan/2-years/',
                  '/en/quran/khatam-planner/7-days/', '/en/quran/memorization-planner/'):
            self.assertIn('https://alagme.com' + u, xml)
        # النسخ المطابقة للصفحة الرئيسية بتتحول لها، فمش في السايت ماب
        self.assertNotIn('https://alagme.com/quran/hifz-plan/3-years/', xml)
        self.assertNotIn('https://alagme.com/en/quran/khatam-planner/30-days/', xml)


class KidsCornerTests(TestCase):
    def test_stories_data(self):
        from . import kids_stories as ks
        stories = ks.stories()
        self.assertEqual(len(stories), 30)
        self.assertEqual(len({s['id'] for s in stories}), 30)
        self.assertEqual(sum(len(s['quiz']) for s in stories), 90)
        self.assertGreater(ks.max_stars(), 400)  # + مسابقة السور والآداب والأذكار والألعاب
        self.assertLessEqual(ks.STARS_FOR_CERTIFICATE, ks.max_stars())
        for s in stories:
            self.assertEqual(len(s['quiz']), 3, s['id'])
            for q in s['quiz']:
                self.assertEqual(len(set(q['options'])), 3)
                self.assertTrue(0 <= q['answer'] < 3)
        # الحكايات في المقالات نفسها (من غير صفحات مكررة)، والرابط بيوصل لقسم الحكاية
        pages = {}
        for s in stories:
            path, _, anchor = s['url'].partition('#')
            if path not in pages:
                r = self.client.get(path)
                self.assertEqual(r.status_code, 200, path)
                pages[path] = r.content.decode()
            if anchor:
                self.assertIn(f'id="{anchor}"', pages[path], s['id'])

    def test_page_renders_and_indexable(self):
        r = self.client.get('/kids/')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, 'rel="canonical" href="https://alagme.com/kids/"')
        self.assertContains(r, 'class="kd-card"', count=30)
        self.assertContains(r, 'id="kd-data"')
        self.assertContains(r, 'js/kids')
        self.assertContains(r, 'ref=kids-corner')
        self.assertContains(r, 'id="cert"')
        data = json.loads(r.content.decode().split('id="kd-data" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(len(data), 30)
        self.assertEqual(len(data['yunus']), 3)
        self.assertEqual(len(data['khidr']), 3)

    def test_quiz_box_on_story_articles(self):
        r = self.client.get('/blog/musa-story-for-kids/')
        self.assertContains(r, 'data-quiz="nuh"')
        self.assertContains(r, 'data-quiz="yunus"')
        self.assertContains(r, 'href="/kids/"')
        self.assertContains(self.client.get('/blog/hud-story-for-kids/'), 'data-quiz="hud"')
        self.assertNotContains(self.client.get('/blog/quran-stories-for-kids-index/'), 'data-quiz=')

    def test_links_and_sitemap(self):
        self.assertContains(self.client.get('/sitemap.xml'), 'https://alagme.com/kids/</loc>')
        self.assertContains(self.client.get('/'), '/kids/')
        self.assertContains(self.client.get('/quran/for-kids/'), '/kids/')
        self.assertContains(self.client.get('/llms.txt'), '/kids/')
        from types import SimpleNamespace

        from blog.cta import tools_for
        self.assertEqual(tools_for(SimpleNamespace(title='قصة', slug='x'), 'kids')[0][0], '/kids/')


class KidsActivitiesTests(TestCase):
    """أقسام ركن الأطفال الجديدة: مسابقة السور، الآداب، الأذكار، الألعاب"""

    def test_data_valid(self):
        import glob
        import os
        import re

        from django.conf import settings

        from courses.tajweed import norm
        from . import kids_activities as ka, kids_stories as ks
        arts = {os.path.basename(f).split('_', 1)[1][:-4]
                for f in glob.glob(os.path.join(settings.BASE_DIR, 'content_seed', 'articles', '*.txt'))}
        verses = [' ' + ' '.join(norm(w) for w in t.split()) + ' ' for n in range(1, 115) for _, t in quran.verses(n)]
        sets = ks.surah_sets() + ka.adab() + ka.adhkar_quiz()
        ids = [s['id'] for s in sets] + [s['id'] for s in ks.stories()]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ks.surah_sets()), 70)
        for s in ks.surah_sets():
            self.assertIn(s['article'], arts)
        for s in sets:
            self.assertEqual(len(s['quiz']), 3, s['id'])
            for q in s['quiz']:
                self.assertEqual(len(set(q['options'])), 3, (s['id'], q['q']))
                # أي نص بين ﴿ ﴾ لازم يكون من المصحف فعلًا
                for frag in re.findall('﴿([^﴾]*)﴾', q['q'] + q['why'] + ''.join(q['options']) + s.get('text', '')):
                    n = ' ' + ' '.join(norm(w) for w in frag.split()) + ' '
                    self.assertTrue(any(n in v for v in verses), (s['id'], frag))
        for g in ka.prophet_game():
            self.assertEqual(len(g['clues']), 3)
            self.assertEqual(g['options'][g['answer']], g['name'])
            self.assertEqual(len(set(g['options'])), 4)
        from . import kids_games2, qbank
        self.assertEqual(ks.max_stars(), sum(len(s['quiz']) for s in ks.stories()) + 3 * len(sets) + ka.game_max()
                         + qbank.max_stars() + kids_games2.max_stars())

    def test_pages(self):
        from . import kids_stories as ks
        sitemap = self.client.get('/sitemap.xml').content.decode()
        for u in ('/kids/surahs/', '/kids/adab/', '/kids/adhkar/', '/kids/games/'):
            r = self.client.get(u)
            self.assertEqual(r.status_code, 200, u)
            self.assertNotIn('X-Robots-Tag', r)
            self.assertContains(r, f'rel="canonical" href="https://alagme.com{u}"')
            self.assertContains(r, f'data-max="{ks.max_stars()}"')
            self.assertContains(r, 'class="kd-nav"')
            self.assertIn(f'https://alagme.com{u}</loc>', sitemap)
            self.assertContains(self.client.get('/kids/'), f'href="{u}"')
        self.assertContains(self.client.get('/kids/surahs/'), 'class="kd-card"', count=len(ks.surah_sets()))
        r = self.client.get('/kids/adhkar/')
        self.assertContains(r, 'data-dhikr="kursi"')
        self.assertContains(r, dict(quran.verses(2))[255] + '﴾')  # آية الكرسي كاملة من المصحف نفسه
        self.assertContains(r, 'js/kids_games')
        r = self.client.get('/kids/games/')
        self.assertContains(r, 'id="kd-games"')
        self.assertContains(r, 'data-order="112"')
        self.assertContains(r, 'data-guess="0"')

    def test_quiz_box_on_surah_articles(self):
        r = self.client.get('/blog/surat-luqman-for-kids/')
        self.assertContains(r, 'data-quiz="s-luqman"')


class WeeklySurahBankTests(TestCase):
    def test_surah_quiz_joins_from_week_3(self):
        from . import kids_stories, weekly_quiz as wq
        surah_ids = {s['id'] for s in kids_stories.surah_sets()}
        self.assertFalse(surah_ids & {q['group'] for q in wq._kids_bank('ar', wq.SURAH_QUIZ_FROM - 1)})
        self.assertTrue(surah_ids & {q['group'] for q in wq._kids_bank('ar', wq.SURAH_QUIZ_FROM)})
        self.assertFalse(surah_ids & {q['group'] for q in wq._kids_bank('en', 10)})


class EnglishKidsActivitiesTests(TestCase):
    """النسخة الإنجليزي من الآداب والأذكار والألعاب"""

    def test_translations_complete(self):
        from . import kids_activities as ka, kids_activities_en as en
        self.assertEqual([a['id'] for a in en.ADAB], [a['id'] for a in ka.ADAB])
        self.assertEqual([a['id'] for a in en.ADHKAR_QUIZ], [a['id'] for a in ka.ADHKAR_QUIZ])
        self.assertEqual(set(en.ADHKAR), {d['id'] for _, items in ka.ADHKAR for d in items})
        self.assertEqual(len(en.ADHKAR_GROUPS), len(ka.ADHKAR))
        self.assertEqual(set(en.PROPHETS), {pid for pid, _, _ in ka.PROPHETS})
        for s in ka.adab('en') + ka.adhkar_quiz('en'):
            self.assertEqual(len(s['quiz']), 3)
            for q in s['quiz']:
                self.assertEqual(len(set(q['options'])), 3, q['q'])
        for ar, g in zip(ka.prophet_game('ar'), ka.prophet_game('en')):
            self.assertEqual(g['options'][g['answer']], g['name'])
            self.assertEqual((ar['id'], ar['answer']), (g['id'], g['answer']))

    def test_pages(self):
        from . import kids_stories as ks
        sitemap = self.client.get('/sitemap.xml').content.decode()
        for name in ('adab', 'adhkar', 'games'):
            u = f'/en/kids/{name}/'
            r = self.client.get(u)
            self.assertEqual(r.status_code, 200, u)
            self.assertContains(r, '<html lang="en"')
            self.assertContains(r, f'data-max="{ks.max_stars("en")}"')
            self.assertContains(r, f'hreflang="ar" href="https://alagme.com/kids/{name}/"')
            self.assertContains(self.client.get(f'/kids/{name}/'), f'hreflang="en" href="https://alagme.com{u}"')
            self.assertIn(f'https://alagme.com{u}</loc>', sitemap)
            self.assertContains(self.client.get('/en/kids/'), f'href="{u}"')
        r = self.client.get('/en/kids/adhkar/')
        self.assertContains(r, 'In Your name, O Allah, I die and I live.')
        self.assertContains(r, '(Az-Zukhruf 43:13-14)')
        self.assertContains(self.client.get('/en/kids/games/'), 'Musa (Moses)')


class EnglishKidsCornerTests(TestCase):
    def test_english_data_and_page(self):
        from . import kids_stories as ks
        stories = ks.stories('en')
        self.assertEqual(len(stories), 20)
        self.assertEqual(sum(len(s['quiz']) for s in ks.STORIES_EN), 60)
        self.assertGreater(ks.max_stars('en'), 150)  # + الآداب والأذكار والألعاب
        for s in stories:
            self.assertTrue(s['article'].endswith('-for-kids-english'))
            self.assertEqual(self.client.get(s['url']).status_code, 200, s['url'])
            self.assertEqual(len(s['quiz']), 3)
        r = self.client.get('/en/kids/')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, '<html lang="en" dir="ltr">')
        self.assertContains(r, 'class="kd-card"', count=20)
        self.assertContains(r, 'hreflang="ar" href="https://alagme.com/kids/"')
        self.assertContains(r, 'ref=kids-corner-en')
        self.assertContains(self.client.get('/kids/'), 'hreflang="en" href="https://alagme.com/en/kids/"')
        self.assertContains(self.client.get('/sitemap.xml'), 'https://alagme.com/en/kids/</loc>')

    def test_english_article_box_and_links(self):
        r = self.client.get('/blog/surah-yusuf-for-kids-english/')
        self.assertContains(r, 'data-quiz="yusuf"')
        self.assertContains(r, 'Answer the quiz and earn stars')
        self.assertContains(r, 'href="/en/kids/"')
        self.assertNotContains(r, 'أجب عن أسئلة الحكاية')
        self.assertContains(self.client.get('/en/quran/for-kids/'), '/en/kids/')
        self.assertContains(self.client.get('/en/'), 'href="/en/kids/"')


class WeeklyQuizTests(TestCase):
    def test_questions_stable_and_varied(self):
        from datetime import date

        from . import weekly_quiz as wq
        self.assertEqual(wq.week_number(date(2026, 11, 27)), 1)
        self.assertEqual(wq.week_number(date(2026, 12, 3)), 1)
        self.assertEqual(wq.week_number(date(2026, 12, 4)), 2)
        self.assertEqual(wq.week_juz(1), 30)
        for lang in ('ar', 'en'):
            seen = set()
            for n in range(1, 31):
                qs = wq.questions(n, lang)
                self.assertEqual(len(qs), 7)
                self.assertEqual(qs, wq.questions(n, lang))
                for q in qs:
                    self.assertTrue(0 <= q['answer'] < len(q['options']))
                    self.assertEqual(len(set(q['options'])), len(q['options']))
                seen.add(tuple(q['q'] + q.get('text', '') for q in qs))
            self.assertEqual(len(seen), 30)  # كل أسبوع أسئلة مختلفة
        # سؤال الاختبار النهائي لكورس التجويد مبيظهرش في المسابقة
        from courses import tajweed
        final = {q['q'] for q in tajweed.final_questions()}
        for n in range(1, 31):
            self.assertFalse(final & {q['q'] for q in wq.questions(n) if q['cat'] == 'tajweed'})

    def test_pages(self):
        r = self.client.get('/quiz/')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, 'rel="canonical" href="https://alagme.com/quiz/"')
        self.assertContains(r, 'hreflang="en" href="https://alagme.com/en/quiz/"')
        self.assertContains(r, 'id="wq-data"')
        self.assertContains(r, 'data-reminder-box="weekly"')
        self.assertContains(r, 'ref=weekly-quiz')
        data = json.loads(r.content.decode().split('id="wq-data" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(len(data['questions']), 7)
        r = self.client.get('/en/quiz/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, '<html lang="en" dir="ltr">')
        self.assertContains(r, 'Turn on the Friday reminder')
        self.assertContains(self.client.get('/sitemap.xml'), 'https://alagme.com/quiz/</loc>')
        self.assertContains(self.client.get('/'), 'href="/quiz/"')


class JourneyTests(TestCase):
    def test_pages_noindex_with_config(self):
        r = self.client.get('/journey/')
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'noindex')
        self.assertContains(r, 'data-card="course"')
        self.assertContains(r, 'data-card="contest"')
        cfg = json.loads(r.content.decode().split('id="jr-data" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(cfg['urls']['course'], '/tajweed-course/')
        self.assertEqual(len(cfg['names']), 114)
        from . import kids_stories
        self.assertEqual(cfg['kids_max'], kids_stories.max_stars())
        r = self.client.get('/en/journey/')
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'data-card="contest"')
        cfg = json.loads(r.content.decode().split('id="jr-data" type="application/json">')[1].split('</script>')[0])
        self.assertEqual(cfg['urls']['quiz'], '/en/quiz/')
        self.assertNotIn('/journey/', self.client.get('/sitemap.xml').content.decode())
        self.assertContains(self.client.get('/'), 'href="/journey/"')
        self.assertContains(self.client.get('/en/'), 'href="/en/journey/"')

    def test_contest_participant_shown(self):
        from contest.models import Participant
        from contest.views import competition
        comp = competition()
        p = Participant.objects.create(competition=comp, name='مريم', gender='f', age_group='kids', phone='0100000000')
        resp = self.client.get('/journey/')
        self.assertNotContains(resp, 'مسجّل باسم')
        from django.urls import reverse
        self.client.get(reverse('contest_magic', args=[p.token]))  # رابط المتسابق بيسجّل دخوله (الكوكي)
        self.assertContains(self.client.get('/journey/'), 'مسجّل باسم <strong>مريم</strong>')


class QuestionBankTests(TestCase):
    """بنك الأسئلة الدينية للأطفال: المحتوى سليم (الآيات بنص المصحف ومن السورة المذكورة)، والصفحات والطباعة شغالة"""

    def test_content(self):
        import re
        from courses.tajweed import norm
        from . import qbank, quran
        names = {x['name']: x['id'] for x in quran.index()}
        self.assertGreaterEqual(qbank.total(), 200)
        slugs = [t['slug'] for t in qbank.TOPICS]
        self.assertEqual(len(slugs), len(set(slugs)))
        for t in qbank.topics():
            self.assertLessEqual(len(t['description']), 160, t['slug'])
            self.assertGreaterEqual(t['count'], 15, t['slug'])
            qs = [q['q'] for q in t['questions']]
            self.assertEqual(len(qs), len(set(qs)), t['slug'])
            for q in t['questions']:
                self.assertIn(q['age'], qbank.AGES)
                self.assertEqual(len(set(q['options'])), 3, q['q'])
                self.assertEqual(q['options'][q['answer']], q['right'])
                self.assertTrue(q['why'])
                # كل آية مذكور بعدها (السورة: رقم) لازم تكون في الآية دي بنص المصحف
                for m in re.finditer(r'﴿([^﴾]+)﴾\s*\(([^:)]+):\s*(\d+)', q['why']):
                    s = names[m.group(2).strip()]
                    self.assertIn(m.group(1), dict(quran.verses(s))[int(m.group(3))], (t['slug'], q['q']))
                for frag in re.findall('﴿([^﴾]*)﴾', q['why']):
                    n = ' '.join(norm(w) for w in frag.split())
                    self.assertTrue(any(n in ' '.join(norm(w) for w in v.split()) for s in range(1, 115)
                                        for _, v in quran.verses(s)), frag)
        self.assertEqual(len(qbank.bank()), qbank.total())

    def test_pages(self):
        from . import qbank, kids_stories as ks
        r = self.client.get('/kids/questions/')
        self.assertContains(r, 'أسئلة دينية للأطفال مع الإجابات')
        self.assertContains(r, f'data-max="{ks.max_stars()}"')
        sitemap = self.client.get('/sitemap.xml').content.decode()
        self.assertIn('https://alagme.com/kids/questions/</loc>', sitemap)
        for t in qbank.topics():
            self.assertContains(r, t['url'])
            page = self.client.get(t['url'])
            self.assertNotContains(page, '"@type":"Quiz"')  # جوجل وقف دعم «التمارين التطبيقية»
            self.assertContains(page, 'class="qb-q"', count=t['count'])
            self.assertContains(page, f'href="https://alagme.com{t["url"]}"')
            self.assertIn(f'https://alagme.com{t["url"]}</loc>', sitemap)
        self.assertEqual(self.client.get('/kids/questions/nope/').status_code, 404)
        p = self.client.get('/kids/questions/printable/')
        self.assertContains(p, 'id="pg-bank"')
        self.assertContains(p, 'css/print-sheet')
        self.assertContains(self.client.get('/kids/'), '/kids/questions/')


class KidsExpansionTests(TestCase):
    """الألعاب الجديدة، مدرسة العجمي، أوراق العمل، جدول الحلقة، وشهادات الحلقة"""

    def test_new_games_data(self):
        from courses.tajweed import norm
        from . import kids_games2 as g2, quran
        for g in g2.complete_game():
            verses = dict(quran.verses(g['s']))
            self.assertTrue(g['qs'])
            for q in g['qs']:
                self.assertEqual(len(set(norm(o) for o in q['options'])), 3, (g['s'], q['a']))
                right = q['options'][q['answer']]
                toks = verses[q['a']].split()
                self.assertEqual(' '.join(toks[:-1]), q['stem'], (g['s'], q['a']))
                self.assertEqual(norm(g2.WAQF.sub('', toks[-1])), norm(right), (g['s'], q['a']))
        for m in g2.match_game():
            self.assertEqual(len(m['pairs']), 4)
            self.assertEqual(len({p['m'] for p in m['pairs']}), 4)
        for b in g2.memory_game():
            flat = [x for p in b['pairs'] for x in p]
            self.assertEqual(len(flat), len(set(flat)), b['id'])
        d = g2.daily(date(2026, 12, 6))
        self.assertEqual(len(d['qs']), 5)
        self.assertEqual(d, g2.daily(date(2026, 12, 6)))
        self.assertNotEqual(d['qs'], g2.daily(date(2026, 12, 7))['qs'])

    def test_games_and_school_pages(self):
        r = self.client.get('/kids/games/')
        for anchor in ('id="daily"', 'id="complete"', 'id="match"', 'id="memory"', 'kids_games2'):
            self.assertContains(r, anchor)
        en = self.client.get('/en/kids/games/')
        for anchor in ('id="daily"', 'id="complete"', 'id="memory"', 'kids_games2'):
            self.assertContains(en, anchor)
        self.assertNotContains(en, 'id="match"')
        r = self.client.get('/kids/school/')
        self.assertContains(r, 'مدرسة العجمي')
        self.assertContains(r, 'id="sc-cfg"')
        self.assertContains(self.client.get('/kids/'), '/kids/school/')

    def test_worksheets(self):
        from . import worksheets as ws
        r = self.client.get('/kids/worksheets/')
        self.assertEqual(r.status_code, 200)
        sitemap = self.client.get('/sitemap.xml').content.decode()
        for u in ws.urls():
            page = self.client.get(u)
            self.assertEqual(page.status_code, 200, u)
            self.assertContains(page, 'class="sheet')
            self.assertIn(f'https://alagme.com{u}</loc>', sitemap)
        s = ws.surah_sheet(105)
        self.assertEqual(s['slug'], 'surat-al-fil')
        self.assertEqual(len(s['blanks']), 5)
        self.assertEqual(sorted(s['bank']), sorted(b['word'] for b in s['blanks']))
        self.assertEqual(self.client.get('/kids/worksheets/surat-al-baqarah/').status_code, 404)

    def test_teacher_tools(self):
        r = self.client.get('/quran/halaqa-schedule/')
        self.assertContains(r, 'id="hs-surahs"')
        r = self.client.get('/quran/certificate/')
        self.assertContains(r, 'data-mode="batch"')
        self.assertContains(r, 'value="custom"')
        r = self.client.get('/free-tools/')
        self.assertContains(r, '/quran/halaqa-schedule/')
        self.assertContains(r, '/kids/worksheets/')


class CrossLinkTests(TestCase):
    """كل صفحة عن سورة بتوصّل للباقي (المصحف، الحفظ، ورقة العمل، الأسئلة، الألعاب)، والكورسات ⇄ بنك الأسئلة"""

    def test_surah_links_resolve(self):
        from .links import COURSE_LINKS, TOPIC_LINKS, surah_links
        for n in range(1, 115):
            for url, title, emoji in surah_links(n):
                path = url.split('#')[0]
                r = self.client.get(path)
                self.assertIn(r.status_code, (200, 301), (n, url))
        for group in list(TOPIC_LINKS.values()) + list(COURSE_LINKS.values()):
            for url, title, emoji in group:
                self.assertEqual(self.client.get(url.split('#')[0]).status_code, 200, url)

    def test_pages_show_links(self):
        cases = {
            '/quran/105/': '/kids/worksheets/surat-al-fil/',
            '/kids/worksheets/surat-al-fil/': '/courses/juz-amma/day-',
            '/quran/36/hifz/': '/quran/36/',
            '/kids/questions/seerah/': '/courses/seerah-for-kids/',
            '/courses/salah-for-kids/': '/kids/questions/worship/',
            '/courses/juz-amma/day-1/': '/kids/worksheets/surat-an-nas/',
            '/site-index/': '/kids/worksheets/surat-al-fil/',
            '/journey/': 'data-card="daily"',
            '/llms.txt': '/kids/questions/',
        }
        for page, needle in cases.items():
            self.assertContains(self.client.get(page), needle, msg_prefix=page)


class EnglishQuestionBankTests(TestCase):
    """بنك الأسئلة الإنجليزي (/en/kids/questions/): المحتوى سليم، والصفحات و hreflang مع العربي، ونجومه في مخزن الإنجليزي"""

    def test_content(self):
        from . import qbank, kids_stories as ks
        self.assertGreaterEqual(qbank.total('en'), 150)
        ids = set()
        for t in qbank.topics('en'):
            self.assertLessEqual(len(t['description']), 160, t['slug'])
            self.assertTrue(t['url'].startswith('/en/kids/questions/'))
            for q in t['questions']:
                self.assertTrue(q['id'].startswith('qben-'))
                ids.add(q['id'])
                self.assertEqual(len(set(q['options'])), 3, q['q'])
                self.assertEqual(q['options'][q['answer']], q['right'])
                self.assertNotRegex(q['q'] + q['right'] + q['why'], '[؀-ۿ]{3,}')  # English page, no Arabic text
        self.assertEqual(len(ids), qbank.total('en'))
        self.assertGreaterEqual(ks.max_stars('en'), qbank.max_stars('en'))

    def test_pages(self):
        from . import qbank
        r = self.client.get('/en/kids/questions/')
        self.assertContains(r, '<html lang="en" dir="ltr">')
        self.assertContains(r, 'hreflang="ar" href="https://alagme.com/kids/questions/"')
        sitemap = self.client.get('/sitemap.xml').content.decode()
        for t in qbank.topics('en'):
            page = self.client.get(t['url'])
            self.assertNotContains(page, '"@type":"Quiz"')  # جوجل وقف دعم «التمارين التطبيقية»
            self.assertContains(page, 'class="qb-q"', count=t['count'])
            self.assertIn(f'https://alagme.com{t["url"]}</loc>', sitemap)
            if t['slug'] in qbank.by_slug('ar'):
                self.assertContains(page, f'hreflang="ar" href="https://alagme.com/kids/questions/{t["slug"]}/"')
                self.assertContains(self.client.get(f'/kids/questions/{t["slug"]}/'), f'hreflang="en" href="https://alagme.com{t["url"]}"')
        self.assertContains(self.client.get('/en/kids/questions/printable/'), 'id="pg-bank"')
        self.assertEqual(self.client.get('/en/kids/questions/nope/').status_code, 404)


class ShareAndLinksTests(TestCase):
    """شريط المشاركة على أدوات الموقع، وتحويل روابط حاسبة الختمة القديمة"""

    def test_share_bars(self):
        for page in ('/kids/questions/', '/kids/questions/seerah/', '/en/kids/questions/seerah/', '/kids/worksheets/',
                     '/kids/worksheets/surat-al-fil/', '/kids/school/', '/kids/games/', '/en/kids/games/',
                     '/quran/halaqa-schedule/', '/quran/36/hifz/', '/courses/juz-amma/', '/en/courses/arabic-alphabet/'):
            r = self.client.get(page)
            self.assertContains(r, 'data-share-bar', msg_prefix=page)
            self.assertContains(r, 'https://wa.me/?text=', msg_prefix=page)

    def test_old_khatam_links_redirect(self):
        r = self.client.get('/quran/khatam-planner/')
        self.assertRedirects(r, '/quran/khatma/', status_code=301)
        r = self.client.get('/quran/khatam-planner/ramadan/')
        self.assertEqual((r.status_code, r['Location']), (301, '/quran/khatma/ramadan/'))


class AyahPagesTests(TestCase):
    """صفحة لكل آية بالتفسير الميسر + البحث بكلمة"""

    def setUp(self):
        from django.core.cache import cache
        from learning.models import TafsirAyah, TafsirVersion
        TafsirAyah.objects.create(source='arabic_moyassar', sura=2, aya=255, text='تفسير تجريبي لآية الكرسي')
        TafsirVersion.objects.create(source='arabic_moyassar', version='1.0.9', count=6236)
        cache.delete('tafsir:arabic_moyassar')

    def tearDown(self):
        from django.core.cache import cache
        cache.delete('tafsir:arabic_moyassar')

    def test_data_complete(self):
        from learning import ayah, quran
        total = 0
        for m in quran.index():
            for a in range(1, m['count'] + 1):
                assert ayah.plain(m['id'], a).strip()
                total += 1
        self.assertEqual(total, 6236)
        self.assertEqual(len(ayah.all_urls()), 6236)

    def test_page_juz(self):
        from learning import ayah
        self.assertEqual((ayah.page_of(1, 1), ayah.juz_of(1, 1)), (1, 1))
        self.assertEqual((ayah.page_of(2, 255), ayah.juz_of(2, 255)), (42, 3))
        self.assertEqual((ayah.page_of(114, 6), ayah.juz_of(114, 6)), (604, 30))
        self.assertEqual((ayah.juz_of(18, 74), ayah.juz_of(18, 75)), (15, 16))

    def test_ayah_page(self):
        r = self.client.get('/quran/2/255/')
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('آية الكرسي', html)
        self.assertIn('تفسير تجريبي لآية الكرسي', html)
        self.assertIn('مجمع الملك فهد', html)
        self.assertIn('QuranEnc.com (الإصدار 1.0.9)', html)
        self.assertIn('quranenc.com/ar/browse/arabic_moyassar', html)
        # آية لسه تفسيرها متحمّلش: الصفحة شغالة من غير صندوق التفسير
        self.assertNotIn('class="tafsir-box"', self.client.get('/quran/2/254/').content.decode())
        self.assertIn('href="/quran/2/254/"', html)
        self.assertIn('href="/quran/2/256/"', html)
        self.assertIn('ref=ayah-2-255', html)
        # رابط حجز لكل آية (12 ألف رابط مختلف بالعربي والإنجليزي): nofollow عشان جوجل ميزحفش عليهم كلهم
        self.assertIn('rel="nofollow" href="/contact/?program=sufaraa&amp;ref=ayah-2-255', html)
        self.assertIn('rel="nofollow" href="/en/contact/?ref=en-ayah-2-255"', self.client.get('/en/quran/2/255/').content.decode())
        import re
        desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
        self.assertLessEqual(len(desc), 160)
        # آخر آية في سورة → أول آية في اللي بعدها
        self.assertIn('href="/quran/3/1/"', self.client.get('/quran/2/286/').content.decode())
        for bad in ('/quran/2/287/', '/quran/115/1/', '/quran/1/0/'):
            self.assertEqual(self.client.get(bad).status_code, 404)

    def test_surah_page_links_every_ayah(self):
        html = self.client.get('/quran/112/').content.decode()
        for a in range(1, 5):
            self.assertIn(f'href="/quran/112/{a}/"', html)

    def test_search(self):
        from learning import ayah
        total, res = ayah.search('ومن يتق الله يجعل له مخرجا')
        self.assertEqual((total, res[0]['s'], res[0]['a']), (1, 65, 2))
        self.assertGreater(ayah.search('امنوا')[0], 100)   # من غير همزة
        self.assertEqual(ayah.search('ا')[0], 0)
        r = self.client.get('/quran/search/', {'q': 'رب اشرح لي صدري'})
        self.assertContains(r, '/quran/20/25/')
        self.assertEqual(r['X-Robots-Tag'], 'noindex, follow')
        self.assertContains(self.client.get('/quran/search/'), 'ابحث عن آية')

    def test_search_ref_redirect(self):
        for q in ('البقرة 255', '2:255', '٢:٢٥٥', 'سورة البقرة آية 255', 'آية الكرسي'):
            r = self.client.get('/quran/search/', {'q': q})
            self.assertRedirects(r, '/quran/2/255/', fetch_redirect_response=False)

    def test_article_refs_link_to_ayah(self):
        from core.templatetags.content_tags import ayah_audio, rich
        html = ayah_audio(rich('﴿قل هو الله أحد﴾ [الإخلاص: 1] ثم [الإخلاص: 1] و [البقرة: 999]'))
        self.assertEqual(html.count('href="/quran/112/1/"'), 1)
        self.assertNotIn('/quran/2/999/', html)

    def test_sitemap(self):
        from config.sitemaps import AyahSitemap
        sm = AyahSitemap()
        items = sm.items()
        self.assertEqual(len(items), 6237 + 4 + 42 + 114 + 30)   # + الأذكار + الأربعين النووية + تفسير السور + الأجزاء
        self.assertEqual(sm.priority('/quran/2/255/'), 0.8)
        self.assertEqual(sm.priority('/quran/2/1/'), 0.5)
        self.assertEqual(sm.priority('/adhkar/morning/'), 0.9)


class AdhkarTests(TestCase):
    """الأذكار اليومية للكبار + السبحة"""

    def test_pages(self):
        from learning import adhkar
        self.assertContains(self.client.get('/adhkar/'), 'أذكار الصباح')
        for slug in adhkar.SLUG_ORDER:
            r = self.client.get(f'/adhkar/{slug}/')
            self.assertEqual(r.status_code, 200)
            html = r.content.decode()
            import re
            desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
            self.assertLessEqual(len(desc), 160)
            self.assertIn('index, follow', html)
            self.assertIn('data-adhkar=', html)
        self.assertContains(self.client.get('/adhkar/tasbeeh/'), 'data-tasbeeh')
        self.assertEqual(self.client.get('/adhkar/nope/').status_code, 404)

    def test_every_item_has_source_and_count(self):
        from learning import adhkar
        for kind in ('sabah', 'masaa', 'salah', 'nawm'):
            items = adhkar.items(kind)
            self.assertEqual(len({d['id'] for d in items}), len(items), kind)
            for d in items:
                self.assertTrue(d['src'].strip(), d['id'])
                self.assertGreaterEqual(d['count'], 1)
                self.assertTrue(d.get('text') or d.get('quran'), d['id'])

    def test_morning_evening_variants(self):
        from learning import adhkar
        m = {d['id']: d for d in adhkar.items('sabah')}
        e = {d['id']: d for d in adhkar.items('masaa')}
        self.assertTrue(m['mulk']['text'].startswith('أصبحنا'))
        self.assertTrue(e['mulk']['text'].startswith('أمسينا'))
        self.assertIn('kalimat', e)
        self.assertNotIn('kalimat', m)
        self.assertIn('adada', m)
        self.assertNotIn('adada', e)

    def test_quran_from_mushaf(self):
        from learning import adhkar, quran
        kursi = next(d for d in adhkar.items('nawm') if d['id'] == 'kursi')
        self.assertEqual(kursi['quran'][0]['verses'], quran.verses(2, 255, 255))
        self.assertIn('/quran/2/255/', self.client.get('/adhkar/sleep/').content.decode())


class QuranReviewTests(TestCase):
    """«راجع إيه النهارده؟»"""

    def test_units_cover_quran(self):
        from learning import ayah, quran
        units = ayah.review_units()
        self.assertEqual(len({u['id'] for u in units}), len(units))
        for m in quran.index():
            us = [u for u in units if u['s'] == m['id']]
            self.assertEqual((us[0]['from'], us[-1]['to']), (1, m['count']))
            for a, b in zip(us, us[1:]):
                self.assertEqual(b['from'], a['to'] + 1)
        self.assertAlmostEqual(sum(ayah.surah_pages()), 604, delta=1)
        self.assertEqual(len([u for u in units if u['s'] == 2]), 16)

    def test_page(self):
        r = self.client.get('/quran/review/')
        self.assertContains(r, 'rv-units')
        self.assertContains(r, 'js/review')
        self.assertContains(self.client.get('/quran/hifz-tracker/'), '/quran/review/')


class AsmaAllahTests(TestCase):
    """أسماء الله الحسنى: كل اسم ليه دليل، واللي دليله آية لازم الاسم يكون في نصها"""

    def test_evidence(self):
        from learning import asma, ayah
        names = asma.names()
        self.assertEqual(len(names), 99)
        self.assertEqual(len({d['name'] for d in names}), 99)
        sp = ayah._search_raw()['spelled']
        for d in names:
            self.assertTrue(d['meaning'])
            if 'quran' in d:
                verse = ' ' + ayah.norm(sp[d['s'] - 1][d['a'] - 1]) + ' '
                self.assertIn(ayah.norm(d['word']), verse, d['name'])
            else:
                self.assertTrue(d['hadith'] and d['src'], d['name'])

    def test_page(self):
        r = self.client.get('/asma-allah/')
        self.assertContains(r, 'الرزاق')
        self.assertContains(r, '/quran/51/58/')
        self.assertContains(r, 'an-data')
        self.assertContains(r, 'index, follow')


class NawawiTests(TestCase):
    """الأربعون النووية للأطفال"""

    def test_data(self):
        from learning import nawawi
        hs = nawawi.hadiths()
        self.assertEqual(len(hs), 42)
        for h in hs:
            self.assertTrue(h['text'].startswith('عَنْ'), h['n'])
            self.assertTrue(h['src'] and h['explain'] and len(h['lessons']) == 2, h['n'])
            self.assertIn(h['right'], h['opts'])
            self.assertEqual(len(set(h['opts'])), 3, h['n'])
            # التخريج بيتشال من المتن (بيتكتب منفصل)
            self.assertNotIn('حَدِيثٌ حَسَنٌ', h['text'], h['n'])
        self.assertIn('إنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ', hs[0]['text'])
        self.assertIn('وَفِي رِوَايَةٍ لِمُسْلِمٍ', hs[4]['text'])
        self.assertIn('وَفِي رِوَايَةِ غَيْرِ التِّرْمِذِيِّ', hs[18]['text'])

    def test_pages(self):
        r = self.client.get('/kids/nawawi/')
        self.assertContains(r, '/kids/nawawi/42/')
        r = self.client.get('/kids/nawawi/16/')
        self.assertContains(r, 'لا تغضب')
        self.assertContains(r, 'رواه البخاري')
        import re
        desc = re.search(r'<meta name="description" content="([^"]*)"', r.content.decode()).group(1)
        self.assertLessEqual(len(desc), 160)
        self.assertEqual(self.client.get('/kids/nawawi/43/').status_code, 404)


class TafsirJuzTests(TestCase):
    """تفسير السورة كاملة + صفحات الأجزاء + ربط الآيات بالمقالات"""

    def test_juz_cover_quran(self):
        from learning import ayah, quran
        self.assertEqual(sum(ayah.juz(j)['ayat'] for j in range(1, 31)), 6236)
        for j in range(1, 30):
            self.assertEqual(ayah.next_ayah(*ayah.juz(j)['end']), ayah.juz(j + 1)['start'])
        self.assertEqual(ayah.juz(30)['famous'], 'جزء عمّ')
        self.assertEqual(ayah.juz(30)['pages'], (582, 604))
        self.assertEqual(ayah.juz(1)['segs'][0]['name'], quran.surah_name(1))

    def test_pages(self):
        import re
        for url, needle in (('/quran/18/tafsir/', 'تفسير سورة الكهف'), ('/quran/tafsir/', '/quran/114/tafsir/'),
                            ('/quran/juz/', '/quran/juz/30/'), ('/quran/juz/30/', 'جزء عمّ'),
                            ('/quran/juz/16/', 'سورة مريم')):
            r = self.client.get(url)
            self.assertContains(r, needle)
            desc = re.search(r'<meta name="description" content="([^"]*)"', r.content.decode()).group(1)
            self.assertLessEqual(len(desc), 160, url)
        for j in range(1, 31):
            html = self.client.get(f'/quran/juz/{j}/').content.decode()
            desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
            self.assertLessEqual(len(desc), 160, j)
        html = self.client.get('/quran/112/tafsir/').content.decode()
        for a in range(1, 5):
            self.assertIn(f'href="/quran/112/{a}/"', html)
        for bad in ('/quran/115/tafsir/', '/quran/juz/0/', '/quran/juz/31/'):
            self.assertEqual(self.client.get(bad).status_code, 404)
        self.assertContains(self.client.get('/quran/18/'), '/quran/18/tafsir/')

    def test_article_index(self):
        from blog.models import Post
        from django.core.cache import cache
        from learning import ayah
        from blog.models import Category
        from django.contrib.auth import get_user_model
        from django.utils import timezone
        u = get_user_model().objects.create_user('kursi_author', 'ka@example.com', 'x-Pass-12345')
        cat, _ = Category.objects.get_or_create(slug='tafsir-test', defaults={'name': 'تفسير'})
        p = Post.objects.create(title='مقال تجربة عن آية الكرسي', slug='kursi-test', status='published', author=u,
                                category=cat, published_at=timezone.now() - timezone.timedelta(days=30),
                                content='قال تعالى ﴿ٱللَّهُ لَآ إِلَٰهَ إِلَّا هُوَ﴾ [البقرة: 255]')
        cache.delete('ayah:articles:v1')
        self.assertIn(('/blog/kursi-test/', p.title), ayah.articles_for(2, 255))
        self.assertIn(('/blog/kursi-test/', p.title), ayah.articles_for_surah(2, limit=10000))
        self.assertContains(self.client.get('/quran/2/255/'), '/blog/kursi-test/')
        cache.delete('ayah:articles:v1')

    def test_ayah_links_filter(self):
        from core.templatetags.content_tags import ayah_links
        html = ayah_links('<p>﴿x﴾ [الإخلاص: 1] و[الإخلاص: 1] و[البقرة: 999]</p>')
        self.assertEqual(html.count('href="/quran/112/1/"'), 1)
        self.assertNotIn('ayah-play', html)
        self.assertNotIn('/quran/2/999/', html)



class QuranEncTafsirSyncTests(TestCase):
    """تزامن التفسير من QuranEnc: النص بيتخزن زي ما هو، وأي نقص بيلغي التحديث كله"""

    def _fake(self, missing=None):
        from learning import quran

        def get(url, tries=3):
            if '/translations/list/' in url:
                return {'translations': [{'key': 'arabic_moyassar', 'version': '1.0.9', 'last_update': 1700000000,
                                          'title': 'التفسير الميسر'}]}
            s = int(url.rstrip('/').split('/')[-1])
            n = quran.ayah_count(s) - (1 if s == missing else 0)
            return {'result': [{'id': str(a), 'sura': str(s), 'aya': str(a), 'translation': f' تفسير {s}:{a} ',
                                'footnotes': ''} for a in range(1, n + 1)]}
        return get

    def test_sync_and_skip(self):
        from unittest import mock
        from django.core.management import call_command
        from learning import ayah
        from learning.models import TafsirAyah, TafsirVersion
        import learning.management.commands.sync_quranenc_tafsir as cmd
        with mock.patch.object(cmd, '_get', self._fake()), mock.patch.object(cmd.time, 'sleep'):
            call_command('sync_quranenc_tafsir')
        self.assertEqual(TafsirAyah.objects.count(), 6236)
        self.assertEqual(TafsirVersion.objects.get().version, '1.0.9')
        self.assertEqual(ayah.tafsir(2, 255), 'تفسير 2:255')
        self.assertIn('الإصدار 1.0.9', ayah.tafsir_source()['text'])
        # نفس الإصدار: مفيش تحميل تاني
        with mock.patch.object(cmd, '_get', self._fake()) as g:
            pass
        calls = []
        with mock.patch.object(cmd, '_get', side_effect=lambda u, tries=3: calls.append(u) or self._fake()(u)):
            call_command('sync_quranenc_tafsir')
        self.assertEqual(len(calls), 1)

    def test_incomplete_changes_nothing(self):
        from unittest import mock
        from django.core.management import call_command
        from django.core.management.base import CommandError
        from learning.models import TafsirAyah
        import learning.management.commands.sync_quranenc_tafsir as cmd
        TafsirAyah.objects.create(source='arabic_moyassar', sura=1, aya=1, text='قديم')
        with mock.patch.object(cmd, '_get', self._fake(missing=50)), mock.patch.object(cmd.time, 'sleep'):
            with self.assertRaises(CommandError):
                call_command('sync_quranenc_tafsir')
        self.assertEqual(list(TafsirAyah.objects.values_list('text', flat=True)), ['قديم'])


class QuranEncTafsirFilesTests(TestCase):
    """التحميل من ملف sqlite أو csv كامل (أخف على سيرفر QuranEnc من 114 طلب)، وتسجيل الخطأ"""

    def _rows(self):
        from learning import quran
        return [(i, m['id'], a, f'تفسير {m["id"]}:{a}') for i, (m, a) in enumerate(
            ((m, a) for m in quran.index() for a in range(1, m['count'] + 1)), start=1)]

    def _info(self, **urls):
        return {'translations': [dict({'key': 'arabic_moyassar', 'version': '1.1.0', 'title': 'التفسير الميسر'}, **urls)]}

    def test_sqlite(self):
        import json, os, sqlite3, tempfile
        from unittest import mock
        from django.core.management import call_command
        from learning.models import TafsirAyah, TafsirVersion
        import learning.management.commands.sync_quranenc_tafsir as cmd
        fd, path = tempfile.mkstemp(suffix='.sqlite'); os.close(fd)
        con = sqlite3.connect(path)
        con.execute('create table arabic_moyassar (id integer, sura integer, aya integer, translation text, footnotes text)')
        con.executemany('insert into arabic_moyassar values (?,?,?,?, "")', self._rows()); con.commit(); con.close()
        blob = open(path, 'rb').read(); os.remove(path)

        def raw(url, tries=4, timeout=60):
            if url.endswith('.sqlite'):
                return blob
            return json.dumps(self._info(database_uncompressed_url='https://x/a.sqlite')).encode()
        with mock.patch.object(cmd, '_raw', raw), mock.patch.object(cmd.time, 'sleep'):
            call_command('sync_quranenc_tafsir')
        v = TafsirVersion.objects.get()
        self.assertEqual((v.count, v.method, v.version, v.last_error), (6236, 'sqlite', '1.1.0', ''))
        self.assertEqual(TafsirAyah.objects.get(sura=112, aya=1).text, 'تفسير 112:1')

    def test_csv_after_sqlite_fails(self):
        import json
        from unittest import mock
        from django.core.management import call_command
        from django.core.management.base import CommandError
        from learning.models import TafsirVersion
        import learning.management.commands.sync_quranenc_tafsir as cmd
        body = 'id,sura,aya,translation,footnotes\n' + '\n'.join(f'{i},{s},{a},"{t}",' for i, s, a, t in self._rows())

        def raw(url, tries=4, timeout=60):
            if url.endswith('.sqlite'):
                raise CommandError('HTTP 403 sqlite')
            if url.endswith('.csv'):
                return body.encode()
            return json.dumps(self._info(database_uncompressed_url='https://x/a.sqlite', csv_url='https://x/a.csv')).encode()
        with mock.patch.object(cmd, '_raw', raw), mock.patch.object(cmd.time, 'sleep'):
            call_command('sync_quranenc_tafsir')
        self.assertEqual(TafsirVersion.objects.get().method, 'csv')

    def test_error_is_recorded(self):
        from unittest import mock
        from django.core.management import call_command
        from django.core.management.base import CommandError
        from learning.models import TafsirVersion
        import learning.management.commands.sync_quranenc_tafsir as cmd

        def raw(url, tries=4, timeout=60):
            raise CommandError('QuranEnc: فشل التحميل: HTTP 429 ' + url)
        with mock.patch.object(cmd, '_raw', raw), mock.patch.object(cmd.time, 'sleep'):
            with self.assertRaises(CommandError):
                call_command('sync_quranenc_tafsir')
        v = TafsirVersion.objects.get()
        self.assertIn('HTTP 429', v.last_error)
        self.assertIsNotNone(v.attempted_at)
        self.assertEqual(v.count, 0)


class QuranEncNotListedTests(TestCase):
    """التفسير الميسر مش في قائمة الترجمات: نكمّل بالـ API، ولو فشل نسجّل المفاتيح العربي اللي في القائمة"""

    def _get(self, sura_ok=True):
        from django.core.management.base import CommandError
        from learning import quran

        def get(url, tries=3):
            if '/translations/list' in url:
                return {'translations': [{'key': 'arabic_mokhtasar', 'language_iso_code': 'ar', 'version': '1.0.0'}]}
            if not sura_ok:
                raise CommandError('QuranEnc: فشل التحميل: HTTP 404 ' + url)
            s = int(url.rstrip('/').split('/')[-1])
            return {'result': [{'sura': str(s), 'aya': str(a), 'translation': f'ت {s}:{a}'}
                               for a in range(1, quran.ayah_count(s) + 1)]}
        return get

    def test_api_used(self):
        from unittest import mock
        from django.core.management import call_command
        from learning.models import TafsirVersion
        import learning.management.commands.sync_quranenc_tafsir as cmd
        with mock.patch.object(cmd, '_get', self._get()), mock.patch.object(cmd.time, 'sleep'), \
                mock.patch.object(cmd, 'browse_info', return_value={}):
            call_command('sync_quranenc_tafsir')
        v = TafsirVersion.objects.get()
        self.assertEqual((v.count, v.method, v.version), (6236, 'api', ''))
        # من غير إصدار: مفيش تحميل تاني قبل أسبوع
        calls = []
        with mock.patch.object(cmd, '_get', side_effect=lambda u, tries=3: calls.append(u) or self._get()(u)), \
                mock.patch.object(cmd, 'browse_info', return_value={}):
            call_command('sync_quranenc_tafsir')
        self.assertTrue(all('/translations/list' in u for u in calls))

    def test_error_lists_arabic_keys(self):
        from unittest import mock
        from django.core.management import call_command
        from django.core.management.base import CommandError
        from learning.models import TafsirVersion
        import learning.management.commands.sync_quranenc_tafsir as cmd
        with mock.patch.object(cmd, '_get', self._get(sura_ok=False)), mock.patch.object(cmd.time, 'sleep'), \
                mock.patch.object(cmd, 'browse_info', return_value={}):
            with self.assertRaises(CommandError):
                call_command('sync_quranenc_tafsir')
        self.assertIn('arabic_mokhtasar', TafsirVersion.objects.get().last_error)



class QuranEncBrowseAndEnglishTests(TestCase):
    """رقم الإصدار وملف csv من صفحة QuranEnc + صفحات القرآن الإنجليزي"""

    def test_browse_info(self):
        from unittest import mock
        import learning.management.commands.sync_quranenc_tafsir as cmd
        html = ('<a href="https://quranenc.com/downloads/csv/arabic_moyassar_v1.0.3-csv.1.csv">CSV</a>'
                '<a href="/downloads/xml/arabic_moyassar_v1.0.3-xml.1.xml">XML</a>').encode()
        with mock.patch.object(cmd, '_raw', return_value=html):
            info = cmd.browse_info('arabic_moyassar')
        self.assertEqual(info['version'], '1.0.3')
        self.assertTrue(info['csv_url'].endswith('arabic_moyassar_v1.0.3-csv.1.csv'))
        self.assertEqual(info['xml_url'], 'https://quranenc.com/downloads/xml/arabic_moyassar_v1.0.3-xml.1.xml')

    def _seed(self):
        from django.core.cache import cache
        from learning import quran
        from learning.models import TafsirAyah, TafsirVersion
        TafsirAyah.objects.bulk_create([TafsirAyah(source='english_saheeh', sura=m['id'], aya=a, text=f'EN {m["id"]}:{a}')
                                        for m in quran.index() for a in range(1, m['count'] + 1)], batch_size=2000)
        TafsirVersion.objects.create(source='english_saheeh', version='1.1.0', count=6236)
        cache.delete('tafsir:english_saheeh')
        self.addCleanup(cache.delete, 'tafsir:english_saheeh')

    def test_pages_with_translation(self):
        import re
        self._seed()
        for url, needle in (('/en/quran/18/', 'EN 18:10'), ('/en/quran/2/255/', 'Ayat al-Kursi'),
                            ('/en/quran/juz/', '/en/quran/juz/30/'), ('/en/quran/juz/30/', 'Juz Amma'),
                            ('/en/quran/', '/en/quran/114/')):
            r = self.client.get(url)
            self.assertContains(r, needle)
            html = r.content.decode()
            self.assertIn('index, follow', html, url)
            desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
            self.assertLessEqual(len(desc), 160, url)
        html = self.client.get('/en/quran/2/255/').content.decode()
        self.assertIn('EN 2:255', html)
        self.assertIn('version 1.1.0', html)
        self.assertIn('hreflang="ar" href="https://', html)
        self.assertIn('/quran/2/255/', html)
        self.assertIn('/en/quran/2/255/', self.client.get('/quran/2/255/').content.decode())

    def test_noindex_until_synced(self):
        from django.core.cache import cache
        cache.delete('tafsir:english_saheeh')
        r = self.client.get('/en/quran/18/')
        self.assertEqual(r.status_code, 200)
        self.assertIn('noindex', r.content.decode())
        for bad in ('/en/quran/115/', '/en/quran/2/287/', '/en/quran/juz/31/'):
            self.assertEqual(self.client.get(bad).status_code, 404)

    def test_sitemap(self):
        from config.sitemaps import EnQuranSitemap
        sm = EnQuranSitemap()
        self.assertEqual(len(sm.items()), 1 + 30 + 114 + 6236 + 1 + 17 + 1)   # + آيات حسب الموضوع + البحث
        self.assertEqual(sm.priority('/en/quran/2/255/'), 0.5)
        self.assertEqual(sm.priority('/en/quran/2/'), 0.7)


class QuranTopicsTests(TestCase):
    """«آيات عن …» بالعربي والإنجليزي"""

    def test_lists(self):
        from learning import topics
        for t in topics.TOPICS:
            refs = topics.ayat(t[0])
            self.assertGreaterEqual(len(refs), 5, t[0])
            self.assertEqual(list(refs), sorted(refs), t[0])
        self.assertIn((39, 53), topics.ayat('hope'))
        self.assertNotIn((6, 85), topics.ayat('hope'))        # «وإلياس» مش يأس
        self.assertNotIn((82, 7), topics.ayat('justice'))     # «فعدلك» بمعنى سوّاك
        self.assertNotIn((2, 89), topics.ayat('tawbah'))      # «كتاب» مش توبة
        self.assertIn((17, 23), topics.ayat('parents'))
        self.assertIn((2, 183), topics.ayat('fasting'))

    def test_pages(self):
        import re
        for url, needle in (('/quran/topics/', '/quran/topics/patience/'), ('/quran/topics/patience/', 'آيات عن الصبر'),
                            ('/en/quran/topics/', '/en/quran/topics/parents/'),
                            ('/en/quran/topics/parents/', 'Honouring Parents')):
            r = self.client.get(url)
            self.assertContains(r, needle)
            desc = re.search(r'<meta name="description" content="([^"]*)"', r.content.decode()).group(1)
            self.assertLessEqual(len(desc), 160, url)
        html = self.client.get('/quran/topics/parents/').content.decode()
        self.assertIn('href="/quran/17/23/"', html)
        self.assertIn('/en/quran/topics/parents/', html)   # hreflang
        for bad in ('/quran/topics/nope/', '/en/quran/topics/nope/'):
            self.assertEqual(self.client.get(bad).status_code, 404)


class MushafPagesTests(TestCase):
    """المصحف صفحة صفحة"""

    def test_cover(self):
        from learning import ayah
        self.assertEqual(sum(ayah.mushaf_page(p)['ayat'] for p in range(1, 605)), 6236)
        self.assertEqual(ayah.mushaf_page(42)['start'], (2, 253))
        self.assertEqual(ayah.mushaf_page(604)['names'], ['الإخلاص', 'الفلق', 'الناس'])

    def test_pages(self):
        import re
        r = self.client.get('/quran/page/42/')
        self.assertContains(r, 'صفحة 42 من المصحف')
        self.assertContains(r, 'href="/quran/2/255/"')
        desc = re.search(r'<meta name="description" content="([^"]*)"', r.content.decode()).group(1)
        self.assertLessEqual(len(desc), 160)
        self.assertContains(self.client.get('/quran/page/'), '/quran/page/604/')
        self.assertRedirects(self.client.get('/quran/page/', {'p': '42'}), '/quran/page/42/', fetch_redirect_response=False)
        for bad in ('/quran/page/0/', '/quran/page/605/'):
            self.assertEqual(self.client.get(bad).status_code, 404)


class EnglishQuranSearchTests(TestCase):
    """البحث في الترجمة الإنجليزي"""

    def setUp(self):
        from django.core.cache import cache
        from learning.models import TafsirAyah, TafsirVersion
        TafsirAyah.objects.create(source='english_saheeh', sura=2, aya=153, text='O you who have believed, seek help through patience and prayer.')
        TafsirAyah.objects.create(source='english_saheeh', sura=39, aya=53, text='Do not despair of the mercy of Allah.')
        TafsirVersion.objects.create(source='english_saheeh', version='1.1.2', count=6236)
        cache.delete('tafsir:english_saheeh')
        self.addCleanup(cache.delete, 'tafsir:english_saheeh')

    def test_search(self):
        r = self.client.get('/en/quran/search/', {'q': 'patience prayer'})
        self.assertContains(r, '/en/quran/2/153/')
        self.assertNotContains(r, '/en/quran/39/53/"')
        self.assertEqual(r['X-Robots-Tag'], 'noindex, follow')
        self.assertContains(self.client.get('/en/quran/search/', {'q': 'despair'}), '/en/quran/39/53/')
        self.assertContains(self.client.get('/en/quran/search/'), 'Search the Quran in English')

    def test_refs(self):
        for q, url in (('2:255', '/en/quran/2/255/'), ('Al-Kahf 10', '/en/quran/18/10/'), ('fatiha 7', '/en/quran/1/7/')):
            self.assertRedirects(self.client.get('/en/quran/search/', {'q': q}), url, fetch_redirect_response=False)


class AyahTopicLinksTests(TestCase):
    def test_links(self):
        self.assertContains(self.client.get('/quran/39/53/'), 'href="/quran/topics/hope/"')
        self.assertContains(self.client.get('/en/quran/39/53/'), 'href="/en/quran/topics/hope/"')
        self.assertNotContains(self.client.get('/quran/1/1/'), '/quran/topics/hope/')


def _bare(items):
    """[(آية، كلمة)] من غير تشكيل ولا علامات ضبط: ترتيب الحركات في نص المصحف مش لازم يطابق اللي بنكتبه هنا"""
    import re as _re
    import unicodedata
    strip = lambda w: _re.sub('[\u0640\u064b-\u065f\u0670\u06d6-\u06ed\u08f0-\u08ff]', '', unicodedata.normalize('NFD', w))
    return [(a, strip(w)) for a, w in items]


class TajweedEngineTests(TestCase):
    """استخراج أحكام التجويد من رسم المصحف (learning/tajweed.py)"""

    def test_fatiha(self):
        from . import tajweed
        found, odd = tajweed.surah_rules(1)
        self.assertEqual(odd, [])
        self.assertEqual(_bare(found['izhar']), _bare([(7, 'أَنۡعَمۡتَ')]))
        self.assertEqual(len(found['izhar_shafawi']), 4)
        self.assertEqual(_bare(found['lazim_muthaqqal']), _bare([(7, 'ٱلضَّآلِّينَ')]))
        self.assertEqual(len(found['arid']), 7)
        self.assertEqual(len(found['lam_shamsiya']), 8)   # ومنها «الذين»
        self.assertIn(_bare([(7, 'ٱلَّذِينَ')])[0], _bare(found['lam_shamsiya']))
        self.assertEqual(len(found['lam_qamariya']), 4)
        self.assertNotIn('ghunna', found)
        self.assertNotIn('qalqala_sughra', found)

    def test_qadr(self):
        from . import tajweed
        found, _ = tajweed.surah_rules(97)
        self.assertEqual(_bare(found['idgham_ghunna']), _bare([(3, 'خَيۡرࣱ مِّنۡ')]))
        self.assertEqual(_bare(found['idgham_shafawi']), _bare([(4, 'رَبِّهِم مِّن')]))
        self.assertIn(_bare([(1, 'أَنزَلۡنَٰهُ')])[0], _bare(found['ikhfa']))
        self.assertEqual(_bare(found['muttasil']), _bare([(4, 'ٱلۡمَلَـٰٓئِكَةُ')]))
        self.assertEqual(len(found['munfasil']), 2)

    def test_whole_quran_reads_cleanly(self):
        from . import tajweed
        odd = [o for n in range(1, 115) for o in tajweed.surah_rules(n)[1]]
        self.assertEqual(odd, [])
        sakt = [(n, a) for n in range(1, 115) for a, _ in tajweed.surah_rules(n)[0].get('sakt', [])]
        self.assertEqual(sakt, [(18, 1), (36, 52), (69, 28), (75, 27), (83, 14)])
        for n in range(1, 115):   # لفظ الجلالة مش لام شمسية
            for key in ('lam_shamsiya', 'lam_qamariya'):
                for a, w in tajweed.surah_rules(n)[0].get(key, []):
                    self.assertNotIn('ٱللَّه', w, (n, a))

    def test_places_wording(self):
        from .tajweed import places
        self.assertEqual([places(n) for n in (1, 2, 3, 10, 11, 25)],
                         ['موضع واحد', 'موضعين', '3 مواضع', '10 مواضع', '11 موضع', '25 موضع'])


class TajweedPagesTests(TestCase):
    """«أحكام التجويد في سورة X» والفهرس"""

    def setUp(self):
        from django.core.cache import cache
        cache.clear()

    def test_surah_page(self):
        import re
        r = self.client.get('/quran/1/tajweed/')
        self.assertContains(r, '<h1>أحكام التجويد في سورة الفاتحة</h1>', html=False)
        from . import tajweed
        self.assertContains(r, tajweed.surah_rules(1)[0]['izhar'][0][1])
        self.assertContains(r, 'href="/quran/1/7/"')
        self.assertContains(r, 'href="/blog/noon-sakinah-tanween-rules/"')
        self.assertContains(r, '<meta name="robots" content="index, follow')
        html = r.content.decode()
        desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
        self.assertLessEqual(len(desc), 160)
        self.assertIn('"@type":"BreadcrumbList"', html)
        self.assertIn('href="/quran/2/tajweed/"', html)
        self.assertEqual(self.client.get('/quran/115/tajweed/').status_code, 404)

    def test_dedicated_article_wins(self):
        from django.contrib.auth import get_user_model
        from blog.models import Post
        u = get_user_model().objects.create_user('tj', 'tj@example.com', 'x')
        Post.objects.create(title='أحكام التجويد في سورة الملك: أمثلة من السورة', slug='tajweed-mulk-test', author=u,
                            content='كلام', status='published')
        r = self.client.get('/quran/67/tajweed/')
        self.assertContains(r, '<meta name="robots" content="noindex, follow">')
        self.assertContains(r, 'href="/blog/tajweed-mulk-test/"')
        sm = self.client.get('/sitemap-quran-tajweed.xml').content.decode()
        self.assertNotIn('/quran/67/tajweed/', sm)
        self.assertIn('/quran/66/tajweed/', sm)
        self.assertIn('/quran/tajweed/', sm)
        self.assertContains(self.client.get('/quran/66/tajweed/'), '<meta name="robots" content="index, follow')

    def test_index_and_links(self):
        r = self.client.get('/quran/tajweed/')
        self.assertEqual(r.content.decode().count('أحكام التجويد في سورة '), 114)
        self.assertContains(r, 'href="/quran/114/tajweed/"')
        self.assertContains(self.client.get('/quran/36/'), 'href="/quran/36/tajweed/"')
        self.assertContains(self.client.get('/free-tools/'), '/quran/tajweed/')


class SeoFocusTests(TestCase):
    """صفحات الآيات والمصحف اللي عمرها ما ظهرت في جوجل: noindex وبرا السايت ماب (learning/seo_focus.py)"""

    def setUp(self):
        from . import seo_focus
        seo_focus.reset()
        self.addCleanup(seo_focus.reset)

    def _visible(self, paths):
        from core.models import GscVisiblePath
        filler = [f'/blog/p{i}/' for i in range(200)]
        GscVisiblePath.objects.bulk_create([GscVisiblePath(path=p, impressions=1) for p in filler + paths])

    def test_no_data_keeps_everything_open(self):
        from config.sitemaps import AyahSitemap, MushafPagesSitemap
        self.assertContains(self.client.get('/quran/2/7/'), '<meta name="robots" content="index, follow')
        self.assertEqual(len(MushafPagesSitemap().items()), 605)
        self.assertIn('/quran/2/7/', AyahSitemap().items())

    def test_focus_on_pages_people_find(self):
        from config.sitemaps import AyahSitemap, EnQuranSitemap, MushafPagesSitemap
        self._visible(['/quran/3/5/', '/en/quran/4/1/', '/quran/page/42/'])
        self.assertContains(self.client.get('/quran/2/7/'), '<meta name="robots" content="noindex, follow">')
        for path in ('/quran/2/255/', '/quran/3/5/', '/quran/4/1/', '/quran/page/42/'):
            self.assertContains(self.client.get(path), '<meta name="robots" content="index, follow', msg_prefix=path)
        self.assertContains(self.client.get('/quran/page/43/'), '<meta name="robots" content="noindex, follow">')
        self.assertContains(self.client.get('/en/quran/2/7/'), 'noindex, follow')
        ar = AyahSitemap().items()
        self.assertNotIn('/quran/2/7/', ar)
        for u in ('/quran/2/255/', '/quran/3/5/', '/quran/4/1/', '/quran/18/tafsir/', '/adhkar/morning/'):
            self.assertIn(u, ar)
        en = EnQuranSitemap().items()
        self.assertNotIn('/en/quran/2/7/', en)
        self.assertIn('/en/quran/3/5/', en)
        self.assertIn('/en/quran/2/', en)
        self.assertEqual(MushafPagesSitemap().items(), ['/quran/page/', '/quran/page/42/'])

    def test_pages_google_already_indexed_stay_open(self):
        """فحص Search Console لقى الصفحة مفهرسة (PASS): متتقفلش حتى لو لسه مجابتش ظهور"""
        from config.sitemaps import AyahSitemap, MushafPagesSitemap
        from core.models import GscUrlStatus
        self._visible(['/quran/3/5/'])
        GscUrlStatus.objects.create(url='https://alagme.com/en/quran/2/7/', verdict='PASS')
        GscUrlStatus.objects.create(url='https://alagme.com/quran/page/43/', verdict='PASS')
        GscUrlStatus.objects.create(url='https://alagme.com/quran/2/8/', verdict='NEUTRAL')
        self.assertContains(self.client.get('/quran/2/7/'), '<meta name="robots" content="index, follow')
        self.assertContains(self.client.get('/quran/page/43/'), '<meta name="robots" content="index, follow')
        self.assertContains(self.client.get('/quran/2/8/'), '<meta name="robots" content="noindex, follow">')
        self.assertIn('/quran/2/7/', AyahSitemap().items())
        self.assertIn('/quran/page/43/', MushafPagesSitemap().items())
