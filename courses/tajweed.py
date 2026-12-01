"""كورس التجويد المجاني في 30 يوم: المحتوى في tajweed_lessons.py، وهنا التجهيز للعرض والتصحيح.

- الأمثلة: (سورة، آية، 'كلمة|كلمتين'، شرح) → نص الآية من learning.quran والكلمات المطلوبة معلّمة.
- {{a:S:A}} في الشرح بيتحول لنص الآية [السورة: الآية].
- الأسئلة بتتكتب والإجابة الصح أول اختيار، والترتيب بيتلخبط بشكل ثابت لكل سؤال (نفس الترتيب في الدرس والاختبار).
- الاختبار النهائي = السؤال التاني من كل درس عادي (26 سؤال)، وبيتصحح على السيرفر.
- النسخة الإنجليزي (/en/tajweed-course/) نفس الدروس في tajweed_lessons_en.py، وكل الدوال بتاخد lang='ar' أو 'en'."""
import random
import re
from functools import lru_cache

from learning import quran

from .tajweed_lessons import LESSONS as _RAW_AR, WEEKS as _WEEKS_AR
from .tajweed_lessons_en import LESSONS as _RAW_EN, WEEKS as _WEEKS_EN

RECITER = 'Husary_128kbps'
FINAL_Q = 1          # رقم السؤال اللي بيدخل الاختبار النهائي من كل درس
PASS_MARK = 70
_MARKS = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ]')
_MAC = re.compile(r'\{\{a:(\d+):(\d+)(?:-(\d+))?\}\}')
_DATA = {'ar': (_RAW_AR, _WEEKS_AR), 'en': (_RAW_EN, _WEEKS_EN)}
PREFIX = {'ar': '/tajweed-course/', 'en': '/en/tajweed-course/'}
LANGS = tuple(_DATA)


def surah_label(s, lang='ar'):
    if lang == 'en':
        from core.en_content import SURAH_EN
        return SURAH_EN[s - 1][0]
    return quran.surah_name(s)


def norm(w):
    """نفس تطبيع static/js/tasmee.js: من غير تشكيل ولا علامات، وتوحيد الألفات والهمزات"""
    w = _MARKS.sub('', w or '')
    for a, b in (('آ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('ٱ', 'ا'), ('ى', 'ي'), ('ة', 'ه'), ('ؤ', 'و'), ('ئ', 'ي')):
        w = w.replace(a, b)
    w = re.sub('[^ء-ي]', '', w)
    return w.replace('ءا', 'ا')


def expand(text, lang='ar'):
    def rep(m):
        s, a, b = int(m.group(1)), int(m.group(2)), m.group(3) and int(m.group(3))
        vs = dict(quran.verses(s))
        body = ' '.join(f'﴿{vs[i]}﴾' for i in range(a, (b or a) + 1))
        ref = f'{a}-{b}' if b else f'{a}'
        if lang == 'en':
            return f'{body} ({surah_label(s, lang)} {s}:{ref})'
        return f'{body} [{surah_label(s)}: {ref}]'
    return _MAC.sub(rep, text or '')


def example(s, a, phrases, note, lang='ar'):
    tokens = dict(quran.verses(s))[a].split()
    normed = [norm(t) for t in tokens]
    marked = set()
    for ph in phrases.split('|'):
        want = [norm(x) for x in ph.split()]
        hit = next((i for i in range(len(normed) - len(want) + 1) if normed[i:i + len(want)] == want), -1)
        if hit < 0:
            raise ValueError(f'«{ph}» مش موجودة في {quran.surah_name(s)} {a}')
        marked.update(range(hit, hit + len(want)))
    return {'s': s, 'a': a, 'surah': surah_label(s, lang), 'note': note,
            'tokens': [(t, i in marked) for i, t in enumerate(tokens)],
            'audio': quran.audio_url(RECITER, s, a)}


def _shuffle(qid, options):
    order = list(range(len(options)))
    random.Random(qid).shuffle(order)
    return [options[i] for i in order], order.index(0)


def _quiz(n, items, lang='ar'):
    out = []
    for i, (q, options, why) in enumerate(items):
        qid = f'{n}-{i}' if lang == 'ar' else f'{lang}-{n}-{i}'
        shown, answer = _shuffle(qid, options)
        out.append({'id': qid, 'q': q, 'options': shown, 'answer': answer, 'why': why})
    return out


@lru_cache(maxsize=len(LANGS))
def lessons(lang='ar'):
    out = []
    for raw in _DATA[lang][0]:
        n = raw['n']
        out.append(dict(raw, body=expand(raw['body'], lang), drill=raw.get('drill', ''),
                        examples=[example(*e, lang=lang) for e in raw.get('examples', [])],
                        quiz=_quiz(n, raw.get('quiz', []), lang),
                        url=f'{PREFIX[lang]}day-{n}/'))
    return out


def lesson(n, lang='ar'):
    ls = lessons(lang)
    return ls[n - 1] if 1 <= n <= len(ls) else None


def weeks(lang='ar'):
    ls = lessons(lang)
    return [{'title': t, 'lessons': ls[a - 1:b]} for t, a, b in _DATA[lang][1]]


def final_questions(lang='ar'):
    """[(سؤال من غير الإجابة)] - الإجابات بتفضل على السيرفر"""
    out = []
    for les in lessons(lang):
        if les['kind'] == 'lesson' and len(les['quiz']) > FINAL_Q:
            q = les['quiz'][FINAL_Q]
            out.append({'id': q['id'], 'q': q['q'], 'options': q['options'], 'day': les['n'], 'title': les['title']})
    return out


def grade(data, lang='ar'):
    """data = {qid: رقم الاختيار}. بيرجع (النسبة، الأيام اللي محتاجة مراجعة، عدد الصح، العدد الكلي)"""
    right, review, total = 0, [], 0
    for les in lessons(lang):
        if les['kind'] != 'lesson' or len(les['quiz']) <= FINAL_Q:
            continue
        q = les['quiz'][FINAL_Q]
        total += 1
        if str(data.get(q['id'], '')) == str(q['answer']):
            right += 1
        else:
            review.append(les)
    pct = round(right * 100 / total) if total else 0
    return pct, review, right, total
