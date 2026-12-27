from django.test import TestCase

from qna.models import PublicQuestion


class BoostAnswersCDec27Tests(TestCase):
    """إجابات اتحسنت لكلمات البحث (boost C، 27 ديسمبر): كل واحدة فيها عنوانها الجديد"""

    def test_upgraded_answers_have_new_headings(self):
        cases = {
            'كم-مرة-ورد-النداء-يا-أيها-الذين-آمنوا-في-القرآن': '## نداءات سورة البقرة الأحد عشر وما بعد كل نداء',
            'كيف-أقف-على-سلاسلا-وقواريرا-في-سورة-الإنسان': '## قواريرا عند حفص',
            'متى-أختم-الحفظ-إذا-حفظت-وجها-كل-يوم': '## إذا حفظت كل يوم وجهين متى أختم؟',
            'كم-يستغرق-حفظ-جزء-تبارك': '## سور جزء تبارك وصفحاتها وعدد آياتها',
            'هل-الوقف-على-فويل-للمصلين-خطأ': '## كيف تصل «فويل للمصلين» بما بعدها؟',
        }
        for slug, heading in cases.items():
            q = PublicQuestion.objects.get(slug=slug)
            self.assertIn(heading, q.official_answer.answer_text, slug)
            self.assertTrue(q.is_indexable, slug)
