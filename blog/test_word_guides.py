import json
import re
from xml.etree import ElementTree

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from learning import quran
from .models import Post
from .word_guides import _contrast, _key, _openings, for_verse, library


class WordStudyTests(TestCase):
    def setUp(self):
        # Other blog fixtures replace the seeded posts while caching indexable IDs.
        cache.clear()

    def test_examples_preserve_the_source_and_do_not_repeat_a_group(self):
        guides, _ = library()
        groups = set()
        for g in guides.values():
            refs = tuple((r.s, r.a) for r in g.examples)
            self.assertNotIn(refs, groups)
            groups.add(refs)
            self.assertGreaterEqual(len(refs), 3)
            self.assertEqual(len(set(refs)), len(refs))
            self.assertGreaterEqual(len({r.s for r in g.examples}), 2)
            for r in g.examples:
                original = quran.surah(r.s)['verses'][r.a - 1]
                shown = ' '.join(filter(None, (r.before, r.original, r.after)))
                self.assertEqual(shown.split(), original.split())
                self.assertEqual(_key(g.word), _key(r.original))
            contrast = _contrast(g.examples)
            if contrast:
                self.assertNotEqual(_key(contrast['one']), _key(contrast['two']))

    def test_openings_are_unique_only_within_the_lesson(self):
        for guide in library()[0].values():
            starts = [tuple(map(_key, r.words[:5])) for r in guide.examples]
            for row, text in _openings(guide.examples):
                words = text.split() if text else row.words[:5]
                self.assertLessEqual(len(words), 5)
                self.assertEqual(tuple(words), row.words[:len(words)])
                hits = [s for s in starts if s[:len(words)] == tuple(map(_key, words))]
                self.assertEqual(len(hits) == 1, bool(text))

    def test_exercises_can_be_found_by_word_and_verse(self):
        guide = library()[0]['1-5-2']
        self.assertIn(guide, for_verse(1, 5))
        url = reverse('word_guide', args=[guide.code])
        for query in ('نعبد', 'نَعْبُدُ'):
            page = self.client.get(reverse('word_guides'), {'q': query})
            self.assertContains(page, url)
            self.assertContains(page, 'noindex, follow')
            self.assertContains(self.client.get('/blog/', {'search': query}), url)
        self.assertContains(self.client.get('/quran/1/5/'), url)
        page = self.client.get(url)
        self.assertContains(page, 'class="wg-verse"', count=6)
        self.assertContains(page, 'data-action="retry"')
        self.assertContains(page, '/blog/nabudu-six-contexts/')
        schemas = [json.loads(x) for x in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', page.content.decode(), re.S)]
        self.assertTrue(any(x.get('@type') == 'LearningResource' for x in schemas))
        self.assertEqual(self.client.get('/blog/words/missing/').status_code, 404)
        self.assertEqual(self.client.get('/blog/words/?page=9000').status_code, 404)

    def test_sitemap_only_contains_eligible_guides(self):
        result = self.client.get('/sitemap-word-guides.xml')
        self.assertEqual(result.status_code, 200)
        root = ElementTree.fromstring(result.content)
        paths = {node.text.split('.com', 1)[-1] for node in root.findall('.//{*}loc')}
        guides = library()[0]
        expected = {reverse('word_guide', args=[g.code]) for g in guides.values() if g.indexable}
        self.assertEqual(paths, expected | {reverse('word_guides')})
        short = next(g for g in guides.values() if not g.indexable)
        self.assertContains(self.client.get(reverse('word_guide', args=[short.code])), 'noindex, follow')

    def test_editorial_links_and_companions(self):
        for slug in ('mustaqeem-isra-shuara-practice', 'anamta-baqarah-40-47-122', 'nabudu-six-contexts'):
            post = Post.objects.indexable().get(slug=slug)
            page = self.client.get(reverse('blog_detail', args=[slug]))
            self.assertContains(page, 'ad-in-article')
            self.assertContains(page, 'data-nosnippet')
            for path in re.findall(r'\]\((/[^)]+)\)', post.content):
                with self.subTest(path=path):
                    self.assertEqual(self.client.get(path).status_code, 200)
