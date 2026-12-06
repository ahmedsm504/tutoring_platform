"""صفحات «طريقة حفظ سورة X» (/quran/<n>/hifz/) للسور من 1 لـ 57.

كل حاجة هنا محسوبة من نص المصحف نفسه (learning.quran) وبيانات صفحات مصحف المدينة (learning.mushaf)، فمفيش
رقم أو آية مكتوبة باليد:
- عدد الآيات والكلمات والصفحات والأجزاء.
- خطة حفظ مقسمة على أيام عند حدود الآيات، بثلاث سرعات (ربع صفحة / نص صفحة / صفحة في اليوم)، ويوم مراجعة كل 5 أيام.
- المتشابهات: آيات في السورة بتشترك في 4 كلمات متتالية أو أكتر مع آية تانية (في نفس السورة أو في سورة تانية)،
  والكلمات المختلفة بتتعلّم، عشان الحافظ ياخد باله منها.
- الآيات اللي بتتكرر بنصها جوه السورة (زي ﴿فَبِأَيِّ ءَالَآءِ رَبِّكُمَا تُكَذِّبَانِ﴾).
السور من 58 لـ 114 ليها أيام في كورسات الحفظ (courses.content.juz_*)، وصفحتها بتحوّل لليوم ده."""
import collections
import math
from functools import lru_cache

from . import quran
from .mushaf import JUZ_START, PAGE_START, TOTAL_PAGES

LAST_STANDALONE = 57
K = 4                 # أقل عدد كلمات متتالية مشتركة عشان نعتبرهم متشابهين
MAX_GRAM_HITS = 25    # رباعيات الكلمات المنتشرة جدًا (زي «إن الله على كل») مش بتدل على تشابه حقيقي
PACES = [('light', 'ربع صفحة في اليوم', 0.25), ('medium', 'نصف صفحة في اليوم', 0.5), ('fast', 'صفحة في اليوم', 1.0)]
REVIEW_EVERY = 5


def _norm(w):
    from courses.tajweed import norm
    return norm(w)


@lru_cache(maxsize=1)
def _all():
    """{(سورة، آية): [كلمات مطبّعة]} + فهرس رباعيات الكلمات"""
    toks = {}
    for s in range(1, 115):
        for a, t in quran.verses(s):
            toks[(s, a)] = [_norm(w) for w in t.split()]
    grams = collections.defaultdict(set)
    for k, ws in toks.items():
        for i in range(len(ws) - K + 1):
            grams[tuple(ws[i:i + K])].add(k)
    return toks, grams


def _lcs(a, b):
    """أطول تتابع كلمات مشترك: (الطول، نهايته في a، نهايته في b)"""
    best, prev = (0, 0, 0), [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best[0]:
                    best = (cur[j], i, j)
        prev = cur
    return best


@lru_cache(maxsize=2048)
def _start_page(s, a):
    """رقم صفحة مصحف المدينة اللي فيها الآية"""
    page = 1
    for p, start in enumerate(PAGE_START, 1):
        if start <= (s, a):
            page = p
        else:
            break
    return page


def _juz(page):
    j = 1
    for i, start in enumerate(JUZ_START, 1):
        if start <= page:
            j = i
    return j


def _marked(text, keep):
    """[(كلمة، مختلفة؟)]: الكلمات اللي برة الجزء المشترك بتتعلّم"""
    return [(w, i not in keep) for i, w in enumerate(text.split())]


@lru_cache(maxsize=128)
def similar(n, limit=14):
    """المتشابهات: أقوى تشابه لكل آية في السورة، مترتبة بترتيب الآيات"""
    toks, grams = _all()
    best = {}
    for a in range(1, quran.ayah_count(n) + 1):
        ws = toks[(n, a)]
        cands = set()
        for i in range(len(ws) - K + 1):
            g = grams[tuple(ws[i:i + K])]
            if len(g) <= MAX_GRAM_HITS:
                cands |= g
        cands.discard((n, a))
        for c in sorted(cands):
            if c[0] == n and toks[c] == ws:
                continue  # التكرار بنفس النص جوه السورة له قسم لوحده
            L, ea, eb = _lcs(ws, toks[c])
            if L < K:
                continue
            score = L / max(len(ws), len(toks[c]))
            if score < 0.3 and L < 6:
                continue
            if a not in best or (score, L) > best[a][0]:
                best[a] = ((score, L), c, (ea - L, ea), (eb - L, eb))
    picked = sorted(best.items(), key=lambda kv: kv[1][0], reverse=True)[:limit]
    out = []
    for a, ((score, L), (s2, a2), (sa, ea), (sb, eb)) in sorted(picked):
        mine = dict(quran.verses(n))[a]
        other = dict(quran.verses(s2))[a2]
        out.append({'a': a, 'words': _marked(mine, set(range(sa, ea))),
                    'other': {'s': s2, 'a': a2, 'name': quran.surah_name(s2), 'same': s2 == n,
                              'words': _marked(other, set(range(sb, eb)))},
                    'shared': L, 'identical_core': score >= 0.75})
    return out


@lru_cache(maxsize=128)
def repeats(n):
    """آيات بتتكرر بنصها جوه السورة: [(النص، [أرقام الآيات])]"""
    toks, _ = _all()
    groups = collections.defaultdict(list)
    for a in range(1, quran.ayah_count(n) + 1):
        groups[tuple(toks[(n, a)])].append(a)
    vs = dict(quran.verses(n))
    return [(vs[ayat[0]], ayat) for key, ayat in groups.items() if len(ayat) > 1]


@lru_cache(maxsize=1)
def words_per_page():
    toks, _ = _all()
    return sum(len(w) for w in toks.values()) / TOTAL_PAGES


@lru_cache(maxsize=128)
def facts(n):
    toks, _ = _all()
    meta = quran.index()[n - 1]
    count = meta['count']
    words = sum(len(toks[(n, a)]) for a in range(1, count + 1))
    p1, p2 = _start_page(n, 1), _start_page(n, count)
    pages = round(words / words_per_page(), 1)
    longest = max(range(1, count + 1), key=lambda a: len(toks[(n, a)]))
    return {'n': n, 'name': meta['name'], 'count': count, 'words': words, 'type': meta['type'],
            'type_ar': 'مدنية' if meta['type'] == 'medinan' else 'مكية',
            'page_from': p1, 'page_to': p2, 'pages': max(pages, 0.1),
            'juz': sorted({_juz(p) for p in range(p1, p2 + 1)}),
            'longest': longest, 'longest_words': len(toks[(n, longest)])}


def _split(n, per_day_words):
    """أيام الحفظ: كل يوم آيات متتالية مجموع كلماتها قريب من المقدار، من غير ما نقطع آية"""
    toks, _ = _all()
    days, cur, cur_w = [], [], 0
    for a in range(1, quran.ayah_count(n) + 1):
        w = len(toks[(n, a)])
        if cur and cur_w + w > per_day_words * 1.25:
            days.append((cur[0], cur[-1], cur_w))
            cur, cur_w = [], 0
        cur.append(a)
        cur_w += w
    if cur:
        days.append((cur[0], cur[-1], cur_w))
    return days


@lru_cache(maxsize=128)
def plans(n):
    """لكل سرعة: عدد أيام الحفظ، والأيام بالمراجعة، والجدول"""
    wpp = words_per_page()
    out = []
    for key, label, rate in PACES:
        days = _split(n, wpp * rate)
        rows, d = [], 0
        for i, (a, b, w) in enumerate(days, 1):
            d += 1
            rows.append({'day': d, 'kind': 'new', 'from': a, 'to': b})
            if i % REVIEW_EVERY == 0 and i < len(days):
                d += 1
                rows.append({'day': d, 'kind': 'review', 'from': days[i - REVIEW_EVERY][0], 'to': b})
        d += 1
        rows.append({'day': d, 'kind': 'final', 'from': 1, 'to': quran.ayah_count(n)})
        out.append({'key': key, 'label': label, 'new_days': len(days), 'total_days': d, 'rows': rows,
                    'weeks': math.ceil(d / 7)})
    return out


def course_day(n):
    """لو السورة ليها يوم في كورس حفظ (جزء عم/تبارك/قد سمع): رابط اليوم ده"""
    from courses.engine import all_courses
    for c in all_courses():
        for les in c.lessons:
            if les['kind'] == 'lesson' and n in (les.get('surahs') or ()):
                return les['url']
    return None
