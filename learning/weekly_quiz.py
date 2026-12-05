"""مسابقة الجمعة العائلية (/quiz/ و /en/quiz/): 7 أسئلة جديدة كل جمعة، هي هي لكل الناس طول الأسبوع.

الأسئلة من بنوك موجودة ومراجَعة: آيات من جزء الأسبوع (contest/questions.py: «في أنهي سورة» و«كمّل الآية»)،
وأسئلة دروس كورس التجويد، وأسئلة ركن الأطفال (ومن الأسبوع 3 مسابقة سور القرآن للأطفال كمان). أول أسبوع جزء عمّ، وبعده 29، 28... عشان العيلة تبدأ باللي حافظاه.
مفيش تسجيل: النتايج ولوحة العيلة على جهاز الزائر بس."""
import random
from datetime import date, timedelta
from functools import lru_cache

EPOCH = date(2026, 11, 27)  # يوم جمعة: بداية الأسبوع الأول
CATS = {'ar': {'quran': 'من القرآن', 'tajweed': 'تجويد', 'kids': 'حكايات'},
        'en': {'tajweed': 'Tajweed', 'kids': 'Quran for kids'}}
ORDER = {'ar': ['kids', 'quran', 'tajweed', 'kids', 'quran', 'tajweed', 'kids'],
         'en': ['kids', 'tajweed', 'kids', 'tajweed', 'kids', 'tajweed', 'kids']}


def week_number(today):
    return max(1, (today - EPOCH).days // 7 + 1)


def week_start(n):
    return EPOCH + timedelta(days=7 * (n - 1))


def week_juz(n):
    return 30 - (n - 1) % 30


def _course_bank(lang):
    from courses import tajweed
    out = []
    for les in tajweed.lessons(lang):
        if les['kind'] not in ('lesson', 'review'):
            continue
        for i, q in enumerate(les['quiz']):
            if les['kind'] == 'lesson' and i == tajweed.FINAL_Q:
                continue  # سؤال الاختبار النهائي للشهادة ميتكشفش هنا
            out.append(dict(q, link=les['url'], link_title=les['title'], group=les['n']))
    return out


SURAH_QUIZ_FROM = 3  # من الأسبوع ده أسئلة «مسابقة سور القرآن للأطفال» بتدخل البنك (الأسابيع اللي فاتت متتغيرش)


def _kids_bank(lang, n=1):
    from . import kids_stories
    sets = kids_stories.stories(lang)
    if lang == 'ar' and n >= SURAH_QUIZ_FROM:
        sets = sets + kids_stories.surah_sets()
    return [dict(q, link=s['url'], link_title=s['title'], group=s['id']) for s in sets for q in s['quiz']]


def _pick(rnd, bank, k):
    """k أسئلة من مجموعات (دروس/حكايات) مختلفة"""
    chosen, groups = [], set()
    for q in rnd.sample(bank, len(bank)):
        if q['group'] in groups:
            continue
        chosen.append(q)
        groups.add(q['group'])
        if len(chosen) == k:
            break
    return chosen


def _item(q, cat, lang):
    return {'cat': cat, 'cat_label': CATS[lang][cat], 'q': q['q'], 'text': q.get('text', ''), 'options': list(q['options']),
            'answer': q['answer'], 'why': q['why'], 'link': q.get('link', ''), 'link_title': q.get('link_title', '')}


@lru_cache(maxsize=16)
def questions(n, lang='ar'):
    """أسئلة الأسبوع n بالترتيب (نفس الأسئلة لكل الزوار)"""
    rnd = random.Random(f'weekly-{lang}-{n}')
    pools = {'tajweed': _pick(rnd, _course_bank(lang), ORDER[lang].count('tajweed')),
             'kids': _pick(rnd, _kids_bank(lang, n), ORDER[lang].count('kids'))}
    if 'quran' in ORDER[lang]:
        from contest.questions import day_questions
        from django.urls import reverse
        surah_q, complete_q, _ = day_questions(n, juz=week_juz(n), prefix=f'weekly-{n}')
        pools['quran'] = [dict(q, link=reverse('quran_surah', args=[q['ref'][0]]), link_title='اقرأ السورة واستمع لها')
                          for q in (surah_q, complete_q)]
    out = []
    for cat in ORDER[lang]:
        out.append(_item(pools[cat].pop(0), cat, lang))
    return out
