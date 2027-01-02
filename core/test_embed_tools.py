from html import unescape
from html.parser import HTMLParser

from django.conf import settings
from django.test import TestCase

from core.views_embed import TOOLS, _snippets


class FrameParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.frames = []

    def handle_starttag(self, tag, attrs):
        if tag == 'iframe':
            self.frames.append(dict(attrs))


class EmbedSourceTests(TestCase):
    def test_source_pages_jump_to_matching_widget(self):
        for key, variants in TOOLS.items():
            for lang in ('ar', 'en'):
                url = variants[lang]['full']
                # The review and classroom planning host pages are Arabic.
                prefix = '/en' if url.startswith('/en/') else ''
                with self.subTest(key=key, url=url):
                    self.assertContains(self.client.get(url), f'href="{prefix}/link-to-us/#embed-{key}"')

    def test_embed_codes_and_optional_text_links(self):
        for lang, path in [('ar', '/link-to-us/'), ('en', '/en/link-to-us/')]:
            page = self.client.get(path)
            for item in _snippets(lang):
                key = item['key']
                with self.subTest(lang=lang, key=key):
                    self.assertContains(page, f'id="embed-{key}"', count=1)
                    self.assertContains(page, f'href="#embed-{key}"')
                    self.assertIn(item['link'], unescape(page.content.decode()))
                    self.assertNotIn('<a ', item['code'])
                    parser = FrameParser()
                    parser.feed(item['code'])
                    self.assertEqual(len(parser.frames), 1)
                    frame = parser.frames[0]
                    self.assertEqual(frame['width'], '100%')
                    self.assertEqual(frame['src'], item['src'])
                    self.assertEqual(frame['title'], item['title'])
                    self.assertTrue(item['src'].startswith(settings.CANONICAL_URL + '/embed/'))

    def test_dark_and_light_frames_are_standalone(self):
        for tool in ('halaqa', 'review', 'ramadan', 'hifz', 'khatma'):
            for lang, query in [('ar', '?theme=dark'), ('en', '?lang=en&theme=dark')]:
                with self.subTest(tool=tool, lang=lang):
                    response = self.client.get(f'/embed/{tool}/' + query)
                    self.assertContains(response, TOOLS[tool][lang]['title'])
                    self.assertContains(response, 'background:#14202e')
                    self.assertContains(response, f'lang="{lang}"')
                    self.assertNotContains(response, 'adsbygoogle')
                    self.assertNotIn('X-Frame-Options', response.headers)
                    self.assertEqual(response['X-Robots-Tag'], 'noindex, follow')
            self.assertContains(self.client.get(f'/embed/{tool}/'), 'background:#fff')
