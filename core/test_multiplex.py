from datetime import date

from django.test import TestCase
from django.urls import reverse

from careers.models import JobOpening
from core.free_tools import tools


class MultiplexTests(TestCase):
    slot = 'data-ad-slot="8338579341"'

    def check_page(self, url):
        response = self.client.get(url, follow=True)
        self.assertContains(response, 'adsbygoogle.js', count=1, msg_prefix=url)
        self.assertContains(response, 'js/layout-guards.', count=1, msg_prefix=url)
        self.assertContains(response, self.slot, count=1, msg_prefix=url)
        self.assertContains(response, 'data-ad-format="autorelaxed"', count=1, msg_prefix=url)
        self.assertContains(response, 'data-full-width-responsive="false"', msg_prefix=url)
        self.assertNotContains(response, 'data-full-width-responsive="true"', msg_prefix=url)
        html = response.content.decode()
        self.assertLess(html.index('</main>'), html.index(self.slot))
        self.assertLess(html.index(self.slot), html.index('</body>'))
        return html

    def test_all_tools(self):
        for lang in ('ar', 'en'):
            for tool in tools(lang):
                with self.subTest(tool=tool['url']):
                    self.check_page(tool['href'])

    def test_job_ad_is_outside_application(self):
        job = JobOpening.objects.create(title='Test', h1='Test', slug='ad-placement', date_posted=date.today())
        self.check_page(reverse('careers:list'))
        html = self.check_page(job.get_absolute_url())
        self.assertLess(html.index('</form>'), html.index(self.slot))

    def test_public_sections(self):
        for path in ['/', '/en/', '/fr/', '/about/', '/questions/', '/blog/', '/quran/', '/free-tools/', '/videos/']:
            with self.subTest(path=path):
                self.check_page(path)

    def test_booking_is_ad_free(self):
        for url in ['/contact/', '/en/contact/', '/fr/contact/', '/accounts/thank-you/',
                    '/en/contact/thank-you/', '/fr/contact/merci/']:
            with self.subTest(url=url):
                page = self.client.get(url, follow=True)
                self.assertNotContains(page, 'adsbygoogle')
                self.assertNotContains(page, 'js/layout-guards.')
                self.assertNotContains(page, self.slot)
