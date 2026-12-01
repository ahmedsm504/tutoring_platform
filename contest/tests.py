from datetime import timedelta

from django.test import Client, TestCase
from django.utils import timezone

from learning import quran

from . import questions
from .models import Competition, Entry, Participant
from .views import competition

LANDING = '/ramadan/competition/'
REGISTER = '/ramadan/competition/register/'
ME = '/ramadan/competition/me/'
SUBMIT = '/ramadan/competition/today/'


def correct(day):
    return {f'a{i}': str(q['answer']) for i, q in enumerate(questions.day_questions(day))}


class QuestionTests(TestCase):
    def test_thirty_days_from_the_right_juz(self):
        for d in range(1, 31):
            qs = questions.day_questions(d)
            self.assertEqual(len(qs), 3)
            for q in qs:
                self.assertEqual(len(set(q['options'])), 3, (d, q['kind']))
                self.assertIn(q['answer'], (0, 1, 2))
            s, a = qs[0]['ref']
            self.assertIn((s, a, dict(quran.verses(s))[a]), questions.juz_ayat(d))
            self.assertEqual(qs[0]['options'][qs[0]['answer']], quran.surah_name(s))
            s, a = qs[1]['ref']
            self.assertTrue(dict(quran.verses(s))[a].endswith(qs[1]['options'][qs[1]['answer']]))
            self.assertTrue(qs[2]['lesson_url'].startswith('/tajweed-course/day-'))
        self.assertEqual(questions.day_questions(5), questions.day_questions(5))
        self.assertEqual(questions.grade(5, [correct(5)[f'a{i}'] for i in range(3)]), 3)

    def test_public_hides_answers(self):
        pub = questions.public(questions.day_questions(3))
        self.assertTrue(all('answer' not in q and 'why' not in q for q in pub))


class ContestFlowTests(TestCase):
    def setUp(self):
        self.comp = competition()

    def start(self, days_ago):
        self.comp.start_date = timezone.localdate() - timedelta(days=days_ago)
        self.comp.save()

    def register(self, client=None, **extra):
        data = {'name': 'يوسف', 'phone': '+966 50 111 2222', 'country': 'السعودية', 'age_group': 'kids', 'contact_ok': '1'}
        data.update(extra)
        return (client or self.client).post(REGISTER, data)

    def test_landing_before_start(self):
        self.comp.start_date = timezone.localdate() + timedelta(days=60)
        self.comp.save()
        r = self.client.get(LANDING)
        self.assertEqual(r.status_code, 200)
        self.assertNotIn('X-Robots-Tag', r)
        self.assertContains(r, '"@type":"Event"')
        self.assertContains(r, 'id="register"')
        self.assertContains(r, 'id="rc-demo-data"')
        self.assertContains(r, '60</strong> يوم')
        self.assertContains(r, 'الجوائز هتتعلن')
        self.assertIn('/ramadan/competition/', self.client.get('/sitemap.xml').content.decode())
        self.assertIn('/ramadan/competition/p/', self.client.get('/robots.txt').content.decode())

    def test_register_and_personal_page(self):
        r = self.register()
        self.assertRedirects(r, ME, fetch_redirect_response=False)
        p = Participant.objects.get()
        self.assertEqual((p.name, p.age_group, p.contact_ok), ('يوسف', 'kids', True))
        page = self.client.get(ME)
        self.assertContains(page, 'أهلًا يوسف')
        self.assertContains(page, f'/ramadan/competition/p/{p.token}/')
        self.assertEqual(page['Cache-Control'], 'private, no-store')
        self.register()  # نفس الاسم والرقم: مفيش تسجيل مكرر
        self.assertEqual(Participant.objects.count(), 1)

    def test_register_validation_and_honeypot(self):
        r = self.register(name='', phone='12')
        self.assertContains(r, 'اكتب اسم المتسابق')
        self.assertContains(r, 'اكتب رقم واتساب صحيح')
        self.register(website='spam')
        self.assertFalse(Participant.objects.exists())

    def test_me_requires_registration(self):
        self.assertRedirects(self.client.get(ME), LANDING + '#register', fetch_redirect_response=False)

    def test_daily_entry_points_and_board(self):
        self.start(2)  # النهارده اليوم 3، وامبارح لسه مفتوح
        self.register()
        page = self.client.get(ME)
        self.assertContains(page, 'id="day-3"')
        self.assertContains(page, 'id="day-2"')
        self.assertContains(page, 'الجزء 3')
        data = dict(correct(3), day='3', reading='juz', tasmee='1')
        self.client.post(SUBMIT, data)
        p = Participant.objects.get()
        self.assertEqual((p.points, p.days_active), (28, 1))
        self.client.post(SUBMIT, dict(data, reading='page'))  # مرة واحدة بس في اليوم
        self.client.post(SUBMIT, dict(correct(10), day='10', reading='juz'))  # يوم مش مفتوح
        p.refresh_from_db()
        self.assertEqual((p.points, Entry.objects.count()), (28, 1))
        self.client.post(SUBMIT, {'day': '2', 'reading': 'quarter', 'a0': '9'})
        p.refresh_from_db()
        self.assertEqual((p.points, p.days_active, p.streak(3)), (31, 2, 2))
        page = self.client.get(ME)
        self.assertContains(page, '✓ سجّلت مشاركتك')
        self.assertContains(self.client.get(LANDING), 'يوسف')

    def test_magic_link_logs_in_on_another_device(self):
        self.register()
        p = Participant.objects.get()
        other = Client()
        self.assertRedirects(other.get(f'/ramadan/competition/p/{p.token}/'), ME, fetch_redirect_response=False)
        self.assertContains(other.get(ME), 'أهلًا يوسف')
        self.assertEqual(Client().get('/ramadan/competition/p/wrong-token/').status_code, 404)

    def test_certificates_after_ramadan(self):
        self.start(45)
        regular = Participant.objects.create(competition=self.comp, name='مريم', phone='0100', gender='f', age_group='adults')
        for d in range(1, 21):
            Entry.objects.create(participant=regular, day=d, reading='page', points=1)
        regular.refresh_totals()
        top = Participant.objects.create(competition=self.comp, name='علي', phone='0200', age_group='kids')
        Entry.objects.create(participant=top, day=1, reading='juz', quiz_right=3, points=25)
        top.refresh_totals()
        for i, pts in enumerate((60, 50, 40)):  # 3 كبار قبل مريم، فهي مش من الأوائل
            strong = Participant.objects.create(competition=self.comp, name=f'متسابق {i}', phone=f'09{i}', age_group='adults')
            Entry.objects.create(participant=strong, day=1, reading='juz', quiz_right=3, points=pts)
            strong.refresh_totals()
        nobody = Participant.objects.create(competition=self.comp, name='سعيد', phone='0300')
        r = self.client.get(f'/ramadan/competition/certificate/{regular.token}/')
        self.assertContains(r, 'شهادة مشاركة')
        self.assertContains(r, 'وشاركت')
        r = self.client.get(f'/ramadan/competition/certificate/{top.token}/')
        self.assertContains(r, 'شهادة تفوّق')
        self.assertContains(r, 'المركز الأول')
        self.assertEqual(self.client.get(f'/ramadan/competition/certificate/{nobody.token}/').status_code, 404)
        self.assertNotContains(self.client.get(LANDING), 'id="register"')

    def test_competition_seeded(self):
        self.assertTrue(Competition.objects.filter(slug='ramadan-1448').exists())
