from django.test import TestCase

from qna.models import PublicQuestion


class BoostAnswersBDec28Tests(TestCase):
    """إجابات اتحسنت لكلمات البحث (boost B، 28 ديسمبر): كل واحدة فيها عنوانها الجديد"""

    def test_upgraded_answers_have_new_headings(self):
        cases = {
            'ما-معنى-اسم-الله-الجبار': '## الجبار في اللغة وعند المفسرين',
            'ما-هو-مد-اللين-وكم-أمده': '## حكم مد اللين وصلًا ووقفًا',
            'كيف-أقف-على-الكلمة-المنونة-المنصوبة-مثل-عليما-وغفورا': '## عند الوقف بالسكون كيف تُنطق التاء المربوطة؟',
            'ما-حكم-التاء-في-قالت-طائفة': '## حكم «ودّت طائفة»',
            'هل-نطق-الجيم-كالجيم-القاهرية-في-القرآن-خطأ': '## هل يجب تعطيش الجيم عند قراءة القرآن؟',
        }
        for slug, heading in cases.items():
            q = PublicQuestion.objects.get(slug=slug)
            self.assertIn(heading, q.official_answer.answer_text, slug)
            self.assertTrue(q.is_indexable, slug)
            self.assertNotIn('{{a:', q.official_answer.answer_text, slug)
