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


class BoostAnswersBDec29Tests(TestCase):
    """إجابات اتحسنت لكلمات البحث (boost B، 29 ديسمبر): كل واحدة فيها عنوانها الجديد"""

    CASES = {
        'ما-تفسير-قوله-تعالى-ولا-تقربوا-الزنى-لماذا-قال-لا-تقربوا-وليس-لا-تفعلوا':
            '## الإجابة الصحيحة في سؤال الاختيار من متعدد',
        'what-are-al-mu-awwidhat-and-why-are-they-special':
            "## Al-Mu'awwidhatayn vs Al-Mu'awwidhat at a glance",
    }

    def test_upgraded_answers_have_new_headings(self):
        from django.apps import apps
        from content_seed.seeding import apply_answer_files
        from qna.models import QuestionAnswer
        for slug in self.CASES:
            # سؤال الزنى موجود في الموقع بس مش في بيانات البذر، فنعمله هنا لو مش موجود
            if not PublicQuestion.objects.filter(slug=slug).exists():
                q = PublicQuestion.objects.create(
                    slug=slug, title=slug.replace('-', ' '), question_text=slug.replace('-', ' '),
                    visitor_name='test', status='approved')
                QuestionAnswer.objects.create(question=q, answer_text='إجابة قديمة قصيرة للاختبار فقط')
        apply_answer_files(apps)
        for slug, heading in self.CASES.items():
            q = PublicQuestion.objects.get(slug=slug)
            self.assertIn(heading, q.official_answer.answer_text, slug)
            self.assertTrue(q.is_indexable, slug)
            self.assertNotIn('{{a:', q.official_answer.answer_text, slug)
        zina = PublicQuestion.objects.get(slug=next(iter(self.CASES))).official_answer.answer_text
        self.assertIn('للمبالغة في النهي عن الفعل ودواعيه ومقدماته', zina.split('\n')[0])


class BoostAnswersBDec29EveningTests(TestCase):
    """إجابات اتحسنت لكلمات البحث (مساء 29 ديسمبر): كل واحدة فيها عنوانها الجديد"""

    def test_upgraded_answers_have_new_headings(self):
        cases = {
            'كيف-أقرأ-يلهث-ذلك-واركب-معنا-برواية-حفص': '## ما حكم «يلهث ذلك» عند حفص؟',
            'ما-السور-التي-نزلت-كاملة-مرة-واحدة': '## ما اشتهر ولم يثبت',
            'كيف-أقرأ-التنوين-إذا-جاء-بعده-همزة-وصل-مثل-نوح-ابنه': '## هل «نوح ابنه» من التقاء الساكنين؟',
        }
        for slug, heading in cases.items():
            q = PublicQuestion.objects.get(slug=slug)
            text = q.official_answer.answer_text
            self.assertIn(heading, text, slug)
            self.assertTrue(q.is_indexable, slug)
            self.assertNotIn('{{a:', text, slug)
        self.assertIn('/quran/11/tajweed/', PublicQuestion.objects.get(
            slug='كيف-أقرأ-يلهث-ذلك-واركب-معنا-برواية-حفص').official_answer.answer_text)
