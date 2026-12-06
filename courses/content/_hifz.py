"""أدوات مشتركة لكورسات حفظ الأجزاء (جزء تبارك وجزء قد سمع):
- next_q: سؤال «ما الآية التي بعد …؟» من نص المصحف نفسه، والاختيارات الغلط من نفس السورة، ومفيش آيتين بنفس النص.
- similar_md: متشابهات مقطع اليوم (محسوبة من learning.surah_hifz) كـ markdown، والكلمات المختلفة **بالخط العريض**.
- day(): يبني يوم حفظ كامل (الآيات بالصوت + المتشابهات + السؤالين الآليين + سؤال المعنى المكتوب باليد)."""
import random

from learning import quran


def _norm_text(s, a):
    from courses.tajweed import norm
    return ' '.join(norm(w) for w in dict(quran.verses(s))[a].split())


def next_q(s, a, seed):
    """سؤال: ما الآية التي بعد الآية a؟ (a+1 موجودة في نفس السورة)"""
    count = quran.ayah_count(s)
    assert a < count, (s, a)
    right = a + 1
    # النص اللي في السؤال لازم يكون فريد في السورة، وإلا «اللي بعدها» تبقى ملخبطة
    texts = {i: _norm_text(s, i) for i in range(1, count + 1)}
    assert list(texts.values()).count(texts[a]) == 1, (s, a, 'repeated ayah')
    rnd = random.Random(seed)
    pool = [i for i in range(max(1, a - 6), min(count, a + 7) + 1)
            if i not in (a, right) and texts[i] != texts[right]]
    wrong = rnd.sample(pool, 2) if len(pool) >= 2 else pool + [i for i in range(1, count + 1) if i not in (a, right)][:2 - len(pool)]
    return (f'في سورة {quran.surah_name(s)}: ما الآية التي بعد {{{{t:{s}:{a}}}}}؟', [f'{{{{t:{s}:{right}}}}}'] + [f'{{{{t:{s}:{w}}}}}' for w in wrong],
            f'بعدها في سورة {quran.surah_name(s)} الآية {right}.')


def prev_q(s, a, seed):
    """سؤال: ما الآية التي قبل الآية a؟ (للمقاطع اللي فيها آخر آية في السورة بس)"""
    count = quran.ayah_count(s)
    assert a > 1, (s, a)
    texts = {i: _norm_text(s, i) for i in range(1, count + 1)}
    assert list(texts.values()).count(texts[a]) == 1, (s, a, 'repeated ayah')
    right = a - 1
    rnd = random.Random(seed)
    pool = [i for i in range(max(1, a - 8), min(count, a + 6) + 1) if i not in (a, right) and texts[i] != texts[right]]
    wrong = rnd.sample(pool, 2)
    return (f'في سورة {quran.surah_name(s)}: ما الآية التي قبل {{{{t:{s}:{a}}}}}؟', [f'{{{{t:{s}:{right}}}}}'] + [f'{{{{t:{s}:{w}}}}}' for w in wrong],
            f'قبلها في سورة {quran.surah_name(s)} الآية {right}.')


def similar_md(s, a_from, a_to, limit=4):
    """متشابهات آيات المقطع: كل آية مع شبيهتها، والكلمات المختلفة بالخط العريض"""
    from learning.surah_hifz import similar
    rows = [x for x in similar(s, limit=60) if a_from <= x['a'] <= a_to][:limit]
    if not rows:
        return ''

    def fmt(words):
        return ' '.join(f'**{w}**' if diff else w for w, diff in words)

    out = ['## متشابهات مقطع اليوم',
           'الكلمات **بالخط العريض** هي اللي بتختلف بين الآيتين، وهي اللي الحافظ بيتلخبط فيها:', '']
    for x in rows:
        o = x['other']
        where = f'الآية {o["a"]} من نفس السورة' if o['same'] else f'سورة {o["name"]}: {o["a"]}'
        same = not any(d for _, d in x['words']) and not any(d for _, d in o['words'])
        if same:
            out.append(f'- الآية {x["a"]} هي نفسها حرفيًا ({where}): ﴿{fmt(x["words"])}﴾. احفظ اللي قبلها واللي بعدها في كل موضع عشان متنقلش من سورة لسورة.')
            continue
        out.append(f'- الآية {x["a"]}: ﴿{fmt(x["words"])}﴾')
        out.append(f'  - تشبه ({where}): ﴿{fmt(o["words"])}﴾')
    return '\n'.join(out)


def day(n, s, a_from, a_to, title, goal, body, meaning_q, drill, more=(), seo=True, part=None):
    """يوم حفظ: s السورة، a_from..a_to الآيات. meaning_q = (سؤال، [الصح، غلط، غلط]، الشرح)"""
    count = quran.ayah_count(s)
    # سؤالين آليين من آيات اليوم (مش آخر آية في السورة)
    cands = [a for a in range(a_from, min(a_to, count - 1) + 1)]
    rnd = random.Random(f'{s}-{a_from}-{a_to}')
    picks = []
    for a in rnd.sample(cands, len(cands)):
        try:
            picks.append(next_q(s, a, f'{s}-{a}'))
        except AssertionError:
            continue
        if len(picks) == 2:
            break
    for a in range(a_to, a_from - 1, -1):  # مقطع آخر السورة: «ما الآية التي قبل»
        if len(picks) == 2:
            break
        try:
            q = prev_q(s, a, f'p{s}-{a}')
        except AssertionError:
            continue
        if q not in picks:
            picks.append(q)
    if len(picks) < 2 and a_from > 1:  # يوم آية واحدة: «ما الآية التي بعد» الآية اللي قبل المقطع
        picks.append(next_q(s, a_from - 1, f'b{s}-{a_from}'))
    assert len(picks) == 2, (s, a_from, a_to)
    sim = similar_md(s, a_from, a_to)
    full = body.strip() + ('\n\n' + sim if sim else '')
    les = dict(n=n, kind='lesson', title=title, goal=goal, body=full,
               examples=[(s, a, '', '') for a in range(a_from, a_to + 1)],
               drill=drill, quiz=[picks[0], picks[1], meaning_q], more=list(more), surahs=[s])
    if seo:
        name = quran.surah_name(s)
        t = f'طريقة حفظ سورة {name}: المعنى والمتشابهات بالصوت'
        les['seo'] = dict(title=t if len(t) <= 60 else f'طريقة حفظ سورة {name}: المعنى والمتشابهات',
                          description=f'احفظ سورة {name} خطوة بخطوة: الآيات بصوت الحصري، ومعنى مختصر، وطريقة الحفظ والربط، '
                                      f'ومتشابهات السورة، وأسئلة تختبر حفظك. من كورس الحفظ المجاني.')
    else:
        les['surahs'] = []  # اليوم التاني من نفس السورة: صفحة السورة بتروح لليوم الأول
    return les
