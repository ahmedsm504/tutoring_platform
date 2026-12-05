"""الكورسات المجانية التانية غير التجويد (/courses/<slug>/): نفس فكرة كورس التجويد بالظبط
(درس كل يوم + أمثلة صوتية + أسئلة + اختبار نهائي + شهادة)، والمحتوى في courses/content/<module>.py.

كل ملف محتوى فيه META و WEEKS و LESSONS بنفس شكل courses/tajweed_lessons.py، مع فرق واحد:
المثال (سورة، آية، 'كلمة|كلمتين'، شرح) ممكن الكلمات فيه تكون '' فتظهر الآية كاملة من غير تعليم (لكورس الحفظ)."""
import re
from functools import lru_cache
from importlib import import_module

from learning import quran

from . import tajweed

# slug في الرابط -> اسم ملف المحتوى. الترتيب ده هو ترتيب العرض في /courses/
CATALOG = {
    'noor-al-bayan': 'noor_albayan',
    'makharij': 'makharij',
    'juz-amma': 'juz_amma',
    'waqf-ibtida': 'waqf',
    'juz-tabarak': 'juz_tabarak',
    'juz-qad-sami': 'juz_qadsami',
    'salah-for-kids': 'salah_kids',
    'seerah-for-kids': 'seerah_kids',
    'arkan-for-kids': 'arkan_kids',
}
# كورسات بالإنجليزي (/en/courses/<slug>/): نفس المحرك، وMETA['lang'] = 'en'
CATALOG_EN = {
    'arabic-alphabet': 'arabic_alphabet_en',
}
_BARE = re.compile(r'\{\{t:(\d+):(\d+)\}\}')


def bare(text):
    """{{t:S:A}} = نص الآية بين القوسين من غير اسم السورة ولا الرقم (لأسئلة «إيه الآية اللي بعد كذا؟»)"""
    return _BARE.sub(lambda m: f'﴿{dict(quran.verses(int(m.group(1))))[int(m.group(2))]}﴾', text or '')


FINAL_Q = tajweed.FINAL_Q
PASS_MARK = tajweed.PASS_MARK


def _example(s, a, phrases, note, slug, lang='ar'):
    if phrases:
        return tajweed.example(s, a, phrases, note, lang=lang)
    tokens = dict(quran.verses(s))[a].split()
    return {'s': s, 'a': a, 'surah': tajweed.surah_label(s, lang), 'note': note,
            'tokens': [(t, False) for t in tokens], 'audio': quran.audio_url(tajweed.RECITER, s, a)}


class Course:
    def __init__(self, slug):
        if slug not in CATALOG and slug not in CATALOG_EN:
            raise KeyError(slug)
        mod = import_module(f'courses.content.{CATALOG.get(slug) or CATALOG_EN[slug]}')
        self.slug, self.meta = slug, dict(mod.META)
        self.lang = self.meta.get('lang', 'ar')
        self.prefix = f'/en/courses/{slug}/' if self.lang == 'en' else f'/courses/{slug}/'
        self.lessons = []
        for raw in mod.LESSONS:
            n = raw['n']
            quiz = []
            for i, (q, options, why) in enumerate(raw.get('quiz', [])):
                qid = f'{slug}-{n}-{i}'
                shown, answer = tajweed._shuffle(qid, [bare(o) for o in options])
                quiz.append({'id': qid, 'q': bare(q), 'options': shown, 'answer': answer, 'why': bare(why)})
            self.lessons.append(dict(raw, body=bare(tajweed.expand(raw['body'], self.lang)), drill=raw.get('drill', ''),
                                     examples=[_example(*e, slug=slug, lang=self.lang) for e in raw.get('examples', [])],
                                     quiz=quiz, url=f'{self.prefix}day-{n}/'))
        self.weeks = [{'title': t, 'lessons': self.lessons[a - 1:b]} for t, a, b in mod.WEEKS]

    @property
    def total(self):
        return len(self.lessons)

    def lesson(self, n):
        return self.lessons[n - 1] if 1 <= n <= self.total else None

    def _graded(self):
        return [les for les in self.lessons if les['kind'] == 'lesson' and len(les['quiz']) > FINAL_Q]

    def final_questions(self):
        return [{'id': les['quiz'][FINAL_Q]['id'], 'q': les['quiz'][FINAL_Q]['q'], 'options': les['quiz'][FINAL_Q]['options'],
                 'day': les['n'], 'title': les['title']} for les in self._graded()]

    def grade(self, data):
        right, review = 0, []
        graded = self._graded()
        for les in graded:
            q = les['quiz'][FINAL_Q]
            if str(data.get(q['id'], '')) == str(q['answer']):
                right += 1
            else:
                review.append(les)
        total = len(graded)
        return (round(right * 100 / total) if total else 0), review, right, total


@lru_cache(maxsize=None)
def course(slug):
    return Course(slug)


def all_courses(lang='ar'):
    return [course(s) for s in (CATALOG_EN if lang == 'en' else CATALOG)]
