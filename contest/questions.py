"""أسئلة كل يوم في مسابقة رمضان بتتولد من نص المصحف نفسه (learning.quran) فمفيهاش أخطاء كتابة:
1) في أنهي سورة الآية دي؟ (آية من جزء اليوم)  2) كمّل الآية (من جزء اليوم)  3) سؤال تجويد من بنك كورس التجويد.
ثابتة لكل يوم (نفس الأسئلة لكل المتسابقين)، والتصحيح على السيرفر."""
import random
from functools import lru_cache

from learning import quran
from learning.mushaf import JUZ_FIRST


@lru_cache(maxsize=1)
def _all_ayat():
    out = []
    for s in range(1, 115):
        out += [(s, a, t) for a, t in quran.verses(s)]
    return out


@lru_cache(maxsize=30)
def juz_ayat(j):
    ayat = _all_ayat()
    pos = {(s, a): i for i, (s, a, _) in enumerate(ayat)}
    start = pos[JUZ_FIRST[j - 1]]
    end = pos[JUZ_FIRST[j]] if j < 30 else len(ayat)
    return ayat[start:end]


def _shuffle(seed, correct, wrong):
    opts = [correct] + list(wrong)
    order = list(range(len(opts)))
    random.Random(seed).shuffle(order)
    return [opts[i] for i in order], order.index(0)


def _surah_question(rnd, ayat, seed):
    s, a, text = rnd.choice([x for x in ayat if len(x[2].split()) >= 6] or ayat)
    others = sorted({x[0] for x in ayat} - {s})
    k = 1
    while len(others) < 2:
        for n in (s - k, s + k):
            if 1 <= n <= 114 and n != s and n not in others:
                others.append(n)
        k += 1
    wrong = [quran.surah_name(n) for n in rnd.sample(others, 2)]
    options, answer = _shuffle(seed, quran.surah_name(s), wrong)
    return {'kind': 'surah', 'q': 'في أنهي سورة الآية دي؟', 'text': text, 'options': options, 'answer': answer,
            'why': f'الآية {a} من سورة {quran.surah_name(s)}.', 'ref': (s, a)}


def _complete_question(rnd, ayat, seed):
    cands = [x for x in ayat if len(x[2].split()) >= 8] or ayat
    s, a, text = rnd.choice(cands)
    words = text.split()
    cut = len(words) // 2
    right = ' '.join(words[cut:])
    wrong = []
    for x in rnd.sample(cands, min(len(cands), 12)):
        w = x[2].split()
        tail = ' '.join(w[len(w) // 2:])
        if x[2] != text and tail != right and tail not in wrong:
            wrong.append(tail)
        if len(wrong) == 2:
            break
    options, answer = _shuffle(seed, right, wrong)
    return {'kind': 'complete', 'q': 'كمّل الآية:', 'text': ' '.join(words[:cut]) + ' …', 'options': options, 'answer': answer,
            'why': f'{quran.surah_name(s)}: {a}', 'ref': (s, a)}


def _tajweed_question(day):
    from courses import tajweed
    lessons = [les for les in tajweed.lessons() if les['kind'] == 'lesson']
    les = lessons[(day - 1) % len(lessons)]
    q = les['quiz'][0]
    return {'kind': 'tajweed', 'q': q['q'], 'text': '', 'options': q['options'], 'answer': q['answer'], 'why': q['why'],
            'lesson_url': les['url'], 'lesson_title': les['title']}


@lru_cache(maxsize=64)
def day_questions(day, juz=None, prefix='ramadan-1448'):
    """3 أسئلة اليوم day من الجزء رقم day (أو juz لو اتحدد)"""
    j = juz or min(max(day, 1), 30)
    seed = f'{prefix}-{day}'
    rnd = random.Random(seed)
    ayat = juz_ayat(j)
    return (_surah_question(rnd, ayat, seed + '-s'), _complete_question(rnd, ayat, seed + '-c'), _tajweed_question(day))


def grade(day, answers, prefix='ramadan-1448'):
    """answers = [رقم الاختيار لكل سؤال]. بيرجع عدد الإجابات الصح"""
    qs = day_questions(day, prefix=prefix)
    return sum(1 for q, a in zip(qs, answers) if str(a) == str(q['answer']))


def public(qs, with_answers=False):
    """الأسئلة من غير الإجابات (للفورم) أو بالإجابات (للتجربة والنتيجة)"""
    keep = ('kind', 'q', 'text', 'options', 'lesson_url', 'lesson_title')
    out = []
    for q in qs:
        item = {k: q[k] for k in keep if k in q}
        if with_answers:
            item.update(answer=q['answer'], why=q['why'])
        out.append(item)
    return out
