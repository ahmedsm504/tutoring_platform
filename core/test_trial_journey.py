from django.test import TestCase

from accounts.forms import TrialBookingForm
from accounts.models import TrialBooking
from core.templatetags.content_tags import local_booking_links, rich


class TrialJourneyTests(TestCase):
    def test_digit_normalization_at_both_steps(self):
        for value in ('٠١٠١٢٣٤٥٦٧٨', '۰۱۰۱۲۳۴۵۶۷۸', '01012345678'):
            data = dict(name='Test', phone=value, country='EG', gender='female')
            self.assertEqual(self.client.post('/contact/start/', data).status_code, 200)
            form = TrialBookingForm(data)
            self.assertTrue(form.is_valid())
            self.assertEqual(form.cleaned_data['phone'], '01012345678')
        self.assertEqual(TrialBooking.objects.get().phone, '01012345678')

    def test_legacy_article_links(self):
        html = rich('[Book](/contact/?ref=article) [Other](/en/contact/)')
        self.assertIn('href="/en/contact/?ref=article"', local_booking_links(html, True))
        self.assertEqual(local_booking_links(html, False), html)

    def test_booking_pages_keep_inline_contact_only(self):
        for path in ('/contact/', '/en/contact/', '/fr/contact/'):
            page = self.client.get(path)
            self.assertContains(page, 'wa.me/')
            self.assertNotContains(page, 'class="fab-wa"')

    def test_program_metadata_and_intent(self):
        for slug, phrase in [('nourania', 'من سن 6 سنوات'), ('sufaraa', 'خطة حفظ ومراجعة فردية')]:
            html = self.client.get(f'/programs/{slug}/').content.decode()
            title = html.split('<title>')[1].split('</title>')[0]
            self.assertIn(phrase, title)
            self.assertLessEqual(len(title), 60)
            self.assertIn(f'program={slug}&amp;ref=program-{slug}', html.split('<main')[0])

    def test_hifz_plan_prompt_precedes_table(self):
        html = self.client.get('/quran/hifz-plan/').content.decode()
        self.assertLess(html.index('ref=hifz-plan-result'), html.index('id="pl-table"'))
