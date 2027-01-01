"""خطة حفظ السورة داخل أيام كورسات حفظ الأجزاء (جزء عم/تبارك/قد سمع).

الناس بتدور على «حفظ سورة الجن بسهولة» و«تربيط سورة الجن»، فصفحة اليوم بتوضح:
- H1 بصيغة البحث: «حفظ سورة X بسهولة» (+ الآيات لو السورة مقسومة على أكتر من يوم).
- السورة مقسومة على أنهي أيام في الكورس (روابط)، وعدد آياتها ومكية ولا مدنية (من بيانات المصحف نفسها).
- «اربط المقطع»: آخر آية من المقطع اللي قبله + أول آية النهارده (نص المصحف من learning.quran)،
  وفي آخر مقطع: آخر آية من اللي فاتت عشان يسمّع السورة كاملة متصلة.
كل حاجة محسوبة من الكورس نفسه، مفيش نص مكتوب باليد يتكرر."""
from functools import lru_cache

from learning import quran

HIFZ_COURSES = ('juz-amma', 'juz-tabarak', 'juz-qad-sami')


def _segments(les):
    """[(سورة، من، إلى)] لمقاطع الدرس بترتيب ظهورها"""
    out = []
    for ex in les.get('examples') or []:
        s, a = ex['s'], ex['a']
        if out and out[-1][0] == s and out[-1][2] == a - 1:
            out[-1] = (s, out[-1][1], a)
        else:
            out.append((s, a, a))
    return out


@lru_cache(maxsize=None)
def _days_by_surah(slug):
    from .engine import course
    c = course(slug)
    days = {}
    for les in c.lessons:
        if les['kind'] != 'lesson':
            continue
        for s, a1, a2 in _segments(les):
            days.setdefault(s, []).append({'n': les['n'], 'url': les['url'], 'a1': a1, 'a2': a2})
    return days


def _verse(s, a):
    return dict(quran.verses(s, a, a))[a]


def h1(les, slug):
    """عنوان الصفحة بصيغة البحث، أو None لو الدرس مش يوم حفظ"""
    if slug not in HIFZ_COURSES or les.get('kind') != 'lesson':
        return None
    segs = _segments(les)
    if not segs:
        return None
    names = []
    for s, _, _ in segs:
        if s not in names:
            names.append(s)
    if len(names) == 1:
        s, a1, a2 = segs[0][0], segs[0][1], segs[-1][2]
        name = quran.surah_name(s)
        if a1 == 1 and a2 == quran.ayah_count(s):
            return f'حفظ سورة {name} بسهولة بالصوت'
        if a1 == a2:
            return f'حفظ سورة {name} بسهولة: الآية {a1}'
        return f'حفظ سورة {name} بسهولة: الآيات {a1}–{a2}'
    return 'حفظ ' + ' و'.join(f'سورة {quran.surah_name(s)}' for s in names) + ' بسهولة'


def plan(les, slug):
    """[{surah, name, count, type, days:[...], link_prev:(آية، آية) أو None}] لكل سورة في درس اليوم"""
    if slug not in HIFZ_COURSES or les.get('kind') != 'lesson':
        return []
    by_surah = _days_by_surah(slug)
    out = []
    seen = set()
    for s, a1, a2 in _segments(les):
        if s in seen:
            continue
        seen.add(s)
        meta = quran.index()[s - 1]
        days = [dict(d, current=(d['n'] == les['n'])) for d in by_surah.get(s, [])]
        link = None
        if a1 > 1:  # المقطع ده بيكمل اللي قبله: اربط آخر آية فاتت بأول آية النهارده
            link = {'prev_a': a1 - 1, 'prev': _verse(s, a1 - 1), 'first_a': a1, 'first': _verse(s, a1)}
        out.append({'s': s, 'name': meta['name'], 'count': meta['count'],
                    'type': 'مكية' if meta['type'] == 'meccan' else 'مدنية',
                    'days': days, 'split': len(days) > 1, 'link': link,
                    'whole_today': a1 == 1 and a2 == meta['count']})
    return out
