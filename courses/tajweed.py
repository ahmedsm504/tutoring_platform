"""كورس التجويد المجاني في 30 يوم: المحتوى في tajweed_lessons.py، وهنا التجهيز للعرض والتصحيح.

- الأمثلة: (سورة، آية، 'كلمة|كلمتين'، شرح) → نص الآية من learning.quran والكلمات المطلوبة معلّمة.
- {{a:S:A}} في الشرح بيتحول لنص الآية [السورة: الآية].
- الأسئلة بتتكتب والإجابة الصح أول اختيار، والترتيب بيتلخبط بشكل ثابت لكل سؤال (نفس الترتيب في الدرس والاختبار).
- الاختبار النهائي = السؤال التاني من كل درس عادي (26 سؤال)، وبيتصحح على السيرفر."""
import random
import re
from functools import lru_cache

from learning import quran

from .tajweed_lessons import LESSONS as _RAW, WEEKS

RECITER = 'Husary_128kbps'
FINAL_Q = 1          # رقم السؤال اللي بيدخل الاختبار النهائي من كل درس
PASS_MARK = 70
_MARKS = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ]')
_MAC = re.compile(r'\{\{a:(\d+):(\d+)(?:-(\d+))?\}\}')


def norm(w):
    """نفس تطبيع static/js/tasmee.js: من غير تشكيل ولا علامات، وتوحيد الألفات والهمزات"""
    w = _MARKS.sub('', w or '')
    for a, b in (('آ', 'ا'), ('أ', 'ا'), ('إ', 'ا'), ('ٱ', 'ا'), ('ى', 'ي'), ('ة', 'ه'), ('ؤ', 'و'), ('ئ', 'ي')):
        w = w.replace(a, b)
    w = re.sub('[^ء-ي]', '', w)
    return w.replace('ءا', 'ا')


def expand(text):
    def rep(m):
        s, a, b = int(m.group(1)), int(m.group(2)), m.group(3) and int(m.group(3))
        vs = dict(quran.verses(s))
        body = ' '.join(f'﴿{vs[i]}﴾' for i in range(a, (b or a) + 1))
        return f'{body} [{quran.surah_name(s)}: {a}-{b}]' if b else f'{body} [{quran.surah_name(s)}: {a}]'
    return _MAC.sub(rep, text or '')


def example(s, a, phrases, note):
    tokens = dict(quran.verses(s))[a].split()
    normed = [norm(t) for t in tokens]
    marked = set()
    for ph in phrases.split('|'):
        want = [norm(x) for x in ph.split()]
        hit = next((i for i in range(len(normed) - len(want) + 1) if normed[i:i + len(want)] == want), -1)
        if hit < 0:
            raise ValueError(f'«{ph}» مش موجودة في {quran.surah_name(s)} {a}')
        marked.update(range(hit, hit + len(want)))
    return {'s': s, 'a': a, 'surah': quran.surah_name(s), 'note': note,
            'tokens': [(t, i in marked) for i, t in enumerate(tokens)],
            'audio': quran.audio_url(RECITER, s, a)}


def _shuffle(qid, options):
    order = list(range(len(options)))
    random.Random(qid).shuffle(order)
    return [options[i] for i in order], order.index(0)


def _quiz(n, items):
    out = []
    for i, (q, options, why) in enumerate(items):
        qid = f'{n}-{i}'
        shown, answer = _shuffle(qid, options)
        out.append({'id': qid, 'q': q, 'options': shown, 'answer': answer, 'why': why})
    return out


@lru_cache(maxsize=1)
def lessons():
    out = []
    for raw in _RAW:
        n = raw['n']
        out.append(dict(raw, body=expand(raw['body']), drill=raw.get('drill', ''),
                        examples=[example(*e) for e in raw.get('examples', [])],
                        quiz=_quiz(n, raw.get('quiz', [])),
                        url=f'/tajweed-course/day-{n}/'))
    return out


def lesson(n):
    ls = lessons()
    return ls[n - 1] if 1 <= n <= len(ls) else None


def weeks():
    ls = lessons()
    return [{'title': t, 'lessons': ls[a - 1:b]} for t, a, b in WEEKS]


def final_questions():
    """[(سؤال من غير الإجابة)] - الإجابات بتفضل على السيرفر"""
    out = []
    for les in lessons():
        if les['kind'] == 'lesson' and len(les['quiz']) > FINAL_Q:
            q = les['quiz'][FINAL_Q]
            out.append({'id': q['id'], 'q': q['q'], 'options': q['options'], 'day': les['n'], 'title': les['title']})
    return out


def grade(data):
    """data = {qid: رقم الاختيار}. بيرجع (النسبة، الأيام اللي محتاجة مراجعة، عدد الصح، العدد الكلي)"""
    right, review, total = 0, [], 0
    for les in lessons():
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
