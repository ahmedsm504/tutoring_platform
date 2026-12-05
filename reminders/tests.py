import json
from datetime import datetime, timedelta, timezone as dt_tz

from django.test import TestCase
from django.utils import timezone

from accounts.models import FCMToken
from contest.views import competition

from . import dispatch
from .models import Reminder


def post(client, url, **data):
    return client.post(url, json.dumps(data), content_type='application/json')


class Sent:
    def __init__(self):
        self.calls = []

    def __call__(self, tokens, title, body, url):
        self.calls.append((list(tokens), title, body, url))


def at(hour_cairo, day=0):
    """لحظة UTC بتساوي الساعة دي بتوقيت القاهرة (UTC+2) في يوم القاهرة النهارده + day.
    (لازم نبدأ من تاريخ القاهرة مش تاريخ UTC، وإلا الاختبارات بتفشل لو اشتغلت بين 10 و12 بالليل UTC)"""
    d = timezone.localdate() + timedelta(days=day)
    return datetime(d.year, d.month, d.day, hour_cairo, 5, tzinfo=dt_tz(timedelta(hours=2))).astimezone(dt_tz.utc)


class ReminderApiTests(TestCase):
    def test_subscribe_progress_unsubscribe(self):
        r = post(self.client, '/reminders/subscribe/', token='tok1', kind='course', hour=8, tz=-120, progress=3)
        self.assertEqual(r.status_code, 200)
        rem = Reminder.objects.get()
        self.assertEqual((rem.hour, rem.progress, rem.active), (8, 3, True))
        self.assertEqual(rem.expires, timezone.localdate() + timedelta(days=40))
        self.assertTrue(FCMToken.objects.filter(token='tok1').exists())
        post(self.client, '/reminders/progress/', token='tok1', kind='course', progress=5)
        rem.refresh_from_db()
        self.assertEqual(rem.progress, 5)
        post(self.client, '/reminders/subscribe/', token='tok1', kind='course', hour=22)  # تحديث مش تكرار
        self.assertEqual(Reminder.objects.count(), 1)
        post(self.client, '/reminders/unsubscribe/', token='tok1', kind='course')
        self.assertFalse(Reminder.objects.get().active)

    def test_rejects_bad_input(self):
        self.assertEqual(post(self.client, '/reminders/subscribe/', token='', kind='course').status_code, 400)
        self.assertEqual(post(self.client, '/reminders/subscribe/', token='t', kind='spam').status_code, 400)
        self.assertEqual(self.client.post('/reminders/subscribe/', 'not json', content_type='application/json').status_code, 400)
        self.assertEqual(self.client.get('/reminders/subscribe/').status_code, 405)

    def test_contest_reminder_expires_with_competition(self):
        post(self.client, '/reminders/subscribe/', token='t2', kind='contest', hour=20)
        self.assertEqual(Reminder.objects.get().expires, competition().end_date)


class DispatchTests(TestCase):
    def make(self, token, kind='tasmee', hour=20, progress=0, days=30):
        FCMToken.objects.get_or_create(token=token)
        return Reminder.objects.create(token=token, kind=kind, hour=hour, tz_offset=-120, progress=progress,
                                       expires=timezone.localdate() + timedelta(days=days))

    def test_sends_once_a_day_at_local_hour(self):
        self.make('a')
        self.make('b')
        sent = Sent()
        self.assertEqual(dispatch.run(now=at(19), send=sent), 0)       # لسه بدري
        self.assertEqual(dispatch.run(now=at(20), send=sent), 2)       # الاتنين في رسالة واحدة
        self.assertEqual(len(sent.calls), 1)
        self.assertEqual(sorted(sent.calls[0][0]), ['a', 'b'])
        self.assertEqual(sent.calls[0][3], '/quran/tasmee/')
        self.assertEqual(dispatch.run(now=at(22), send=sent), 0)       # مرة واحدة في اليوم
        self.assertEqual(dispatch.run(now=at(20, day=1), send=sent), 2)  # تاني يوم
        self.assertEqual(Reminder.objects.get(token='a').sent_count, 2)

    def test_course_message_follows_progress_and_stops_at_end(self):
        self.make('c', kind='course', progress=4)
        sent = Sent()
        dispatch.run(now=at(20), send=sent)
        self.assertTrue(sent.calls[0][1].startswith('اليوم 5:'))
        self.assertEqual(sent.calls[0][3], '/tajweed-course/day-5/')
        Reminder.objects.filter(token='c').update(progress=30, last_sent=None)
        dispatch.run(now=at(20, day=1), send=sent)
        self.assertEqual(len(sent.calls), 1)
        self.assertFalse(Reminder.objects.get(token='c').active)

    def test_english_reminders(self):
        r = post(self.client, '/reminders/subscribe/', token='en1', kind='course', hour=20, tz=-120, progress=2, lang='en')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Reminder.objects.get(token='en1').lang, 'en')
        post(self.client, '/reminders/subscribe/', token='en2', kind='tasmee', hour=20, tz=-120, lang='en')
        self.make('ar1')
        sent = Sent()
        dispatch.run(now=at(20), send=sent)
        by_url = {c[3]: c for c in sent.calls}
        self.assertTrue(by_url['/en/tajweed-course/day-3/'][1].startswith('Day 3:'))
        self.assertEqual(by_url['/en/quran/memorization-test/'][0], ['en2'])
        self.assertEqual(by_url['/quran/tasmee/'][0], ['ar1'])  # العربي والإنجليزي في رسايل منفصلة
        # أي قيمة غير en بتبقى عربي
        post(self.client, '/reminders/subscribe/', token='x', kind='tasmee', hour=20, lang='fr')
        self.assertEqual(Reminder.objects.get(token='x').lang, 'ar')

    def test_weekly_quiz_only_on_fridays(self):
        from datetime import timedelta as td
        r = post(self.client, '/reminders/subscribe/', token='w1', kind='weekly', hour=17, tz=-120)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Reminder.objects.get(token='w1').expires, timezone.localdate() + td(days=365))
        sent = Sent()
        days_to_friday = (4 - timezone.localdate().weekday()) % 7
        dispatch.run(now=at(18, day=days_to_friday - 1 if days_to_friday else 6), send=sent)  # يوم قبل الجمعة
        self.assertEqual(sent.calls, [])
        dispatch.run(now=at(18, day=days_to_friday), send=sent)
        self.assertEqual(sent.calls[0][3], '/quiz/')
        self.assertIn('مسابقة الجمعة', sent.calls[0][1])

    def test_expired_and_dead_tokens_stop(self):
        old = self.make('old', days=-2)
        self.make('dead')
        FCMToken.objects.filter(token='dead').delete()
        sent = Sent()
        dispatch.run(now=at(20), send=sent)
        old.refresh_from_db()
        self.assertFalse(old.active)
        self.assertFalse(Reminder.objects.get(token='dead').active)

    def test_contest_only_during_ramadan(self):
        comp = competition()
        comp.start_date = timezone.localdate() + timedelta(days=10)
        comp.save()
        self.make('r', kind='contest', days=60)
        sent = Sent()
        self.assertEqual(dispatch.run(now=at(20), send=sent), 0)
        comp.start_date = timezone.localdate() - timedelta(days=4)
        comp.save()
        dispatch.run(now=at(20), send=sent)
        self.assertEqual(sent.calls[0][1], 'اليوم 5 من مسابقة رمضان 🌙')


class ReminderBoxTests(TestCase):
    def test_english_boxes(self):
        for url, kind in (('/en/tajweed-course/', 'course'), ('/en/tajweed-course/day-3/', 'course'),
                          ('/en/quran/memorization-test/', 'tasmee')):
            r = self.client.get(url)
            self.assertContains(r, f'data-reminder-box="{kind}"')
            self.assertContains(r, 'Turn on the daily reminder')
            self.assertNotContains(r, 'فعّل التذكير اليومي')

    def test_push_direction_follows_text(self):
        from accounts.notifications import _is_rtl
        self.assertTrue(_is_rtl('اليوم 5: الإدغام'))
        self.assertTrue(_is_rtl('🎙️ سمّع وردك'))
        self.assertFalse(_is_rtl('Day 6: Sifat: Why Is Ṭa (ط) Different from Ta (ت)?'))

    def test_boxes_on_pages(self):
        self.assertContains(self.client.get('/tajweed-course/'), 'data-reminder-box="course"')
        self.assertContains(self.client.get('/tajweed-course/day-3/'), 'data-reminder-box="course"')
        self.assertContains(self.client.get('/quran/tasmee/'), 'data-reminder-box="tasmee"')
