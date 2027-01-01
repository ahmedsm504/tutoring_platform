from django.test import TestCase

from qna.models import PublicQuestion


class BoostAnswersADec29Tests(TestCase):
    """إجابات اتحسنت لكلمات البحث (boost A، 29 ديسمبر): كل واحدة فيها عنوانها الجديد"""

    def test_upgraded_answers_have_new_headings(self):
        cases = {
            'ما-حكم-التقاء-الساكنين-بين-كلمتين': '## الفرق بين التقاء الساكنين في كلمة وفي كلمتين',
            'ما-هما-الزهراوان-وما-فضلهما': '## لماذا سميتا الزهراوين؟',
            'كيف-أرتب-الحواميم-السبع-في-ذهني': '## كيف أفرق بين سور الحواميم؟',
            'ما-السورة-الوحيدة-التي-فيها-سجدتا-تلاوة': '## السجدة الثانية في سورة الحج: الآية 77',
            'هل-صحيح-إن-قراءة-سورة-البقرة-تطرد-الشيطان-من-البيت': '## هل تشغيل سورة البقرة في البيت يطرد الشياطين؟',
        }
        for slug, heading in cases.items():
            q = PublicQuestion.objects.get(slug=slug)
            self.assertIn(heading, q.official_answer.answer_text, slug)
            self.assertTrue(q.is_indexable, slug)
            self.assertNotIn('{{a:', q.official_answer.answer_text, slug)


class BoostAnswersAJan1Tests(TestCase):
    """إجابات اتحسنت لكلمات البحث (boost A، 1 يناير): كل واحدة فيها عنوانها الجديد"""

    def test_upgraded_answers_have_new_headings(self):
        cases = {
            'هل-يجوز-قراءة-القرآن-من-الجوال-بدون-وضوء': '## هل يجوز للجنب والحائض القراءة من الجوال؟',
            'كيف-أحفظ-الآيات-الطويلة-جدا-مثل-آية-الدين': '## تقسيم آية الدين للحفظ: 10 مقاطع بالمعنى',
            'لماذا-سميت-سورة-البقرة-بهذا-الاسم': '## سبب تسمية سورة البقرة في سطور',
        }
        for slug, heading in cases.items():
            q = PublicQuestion.objects.get(slug=slug)
            self.assertIn(heading, q.official_answer.answer_text, slug)
            self.assertTrue(q.is_indexable, slug)
            self.assertNotIn('{{a:', q.official_answer.answer_text, slug)
