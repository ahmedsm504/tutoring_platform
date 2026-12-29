from django.test import TestCase

from qna.models import PublicQuestion


class BoostAnswersDDec29Tests(TestCase):
    """إجابات اتحسنت لكلمات البحث (boost D، 29 ديسمبر): كل واحدة فيها عنوانها الجديد"""

    def test_upgraded_answers_have_new_headings(self):
        cases = {
            'كيف-أنطق-حرف-الضاد-نطقا-صحيحا': '## الفرق بين الضاد والظاء',
            'ما-حكم-قول-صدق-الله-العظيم-بعد-الانتهاء-من-القراءة': '## هل يجوز قول صدق الله العظيم بعد قراءة القرآن؟',
            'ما-الفرق-بين-أسماء-الله-الخالق-والبارئ-والمصور': '## معنى اسم الله البارئ',
            'هل-يجوز-سماع-القرآن-وأنا-أشتغل-أو-أذاكر': '## أشغل سورة إيه وأنا بذاكر؟',
        }
        for slug, heading in cases.items():
            q = PublicQuestion.objects.get(slug=slug)
            self.assertIn(heading, q.official_answer.answer_text, slug)
            self.assertTrue(q.is_indexable, slug)
            self.assertNotIn('{{a:', q.official_answer.answer_text, slug)
