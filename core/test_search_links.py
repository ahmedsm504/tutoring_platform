from django.test import TestCase
from django.urls import reverse


class SearchLinksTests(TestCase):
    def test_collection_shortcuts(self):
        for url, target in [('/blog/category/', '/blog/'), ('/questions/question/', '/questions/')]:
            self.assertRedirects(self.client.get(url), target, status_code=301, fetch_redirect_response=False)
        self.assertEqual(self.client.get('/questions/topic/tajweed/99999/').status_code, 404)

    def test_old_site_search_url_redirects(self):
        for url in ('/search?q=%D8%AA%D8%AC%D9%88%D9%8A%D8%AF', '/search/?q=x'):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 301, url)
            self.assertTrue(r['Location'].startswith('/quran/search/?q='), r['Location'])

    def test_topic_hub_page_past_the_end_redirects_to_last_page(self):
        """أسئلة بتتحول لمقالات فالتصنيف بيقصر: الصفحات الأخيرة القديمة بقت 404 في Search Console"""
        from qna.hubs import hub_questions, hub_url, num_pages
        from qna.models import QuestionCategory
        cat = next(c for c in QuestionCategory.objects.all() if hub_questions(c).exists())
        last = num_pages(hub_questions(cat).count())
        r = self.client.get(f'/questions/topic/{cat.slug}/{last + 2}/')
        self.assertEqual(r.status_code, 301)
        self.assertEqual(r['Location'], hub_url(cat, last))

    def test_program_reading_links(self):
        from core.program_pages import PAGES
        from core.templatetags.content_tags import is_latin
        from blog.models import Post
        for slug in PAGES:
            response = self.client.get(reverse('program_page', args=[slug]))
            self.assertEqual(response.status_code, 200)
            self.assertNotContains(response, 'href=""')
            for url, title in response.context['related']:
                self.assertFalse(is_latin(title))
                self.assertTrue(url.startswith('/blog/'))
                self.assertContains(response, f'href="{url}"')
            if slug == 'nourania' and Post.objects.indexable().count() > 500:
                self.assertTrue(response.context['related'])

    def test_question_links(self):
        for topic, program in [('kids', 'nourania'), ('tajweed', 'ghiras'), ('hifz', 'sufaraa')]:
            response = self.client.get('/questions/topic/' + topic + '/')
            self.assertContains(response, f'program={program}&amp;ref=topic-{topic}')
            self.assertContains(response, f'/programs/{program}/')
            self.assertTrue(response.context['other_topics'])
