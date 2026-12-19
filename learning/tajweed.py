"""أحكام التجويد في كل سورة، محسوبة من نص المصحف نفسه (الرسم العثماني لمجمع الملك فهد من QuranEnc).

مصحف المدينة بيكتب الحكم في الرسم، فبنقرأ العلامات بدل ما نخمّن:
- النون الساكنة: عليها سكون (ۡ) = إظهار، ومن غير سكون = إدغام لو الحرف اللي بعدها مشدد أو ي/و وإلا إخفاء،
  وعليها ميم صغيرة (ۢ ۭ) = إقلاب.
- التنوين: المتراكب (ً ٌ ٍ) = إظهار، والمتتابع (ٗ ࣱ ٖ) = إدغام أو إخفاء حسب الحرف اللي بعده، والميم الصغيرة = إقلاب.
- الميم الساكنة: بسكون = إظهار شفوي، ومن غير سكون قبل الباء = إخفاء شفوي، وقبل ميم مشددة = إدغام شفوي.
- علامة المد (ٓ): بعدها همز في نفس الكلمة = متصل، والكلمة اللي بعدها أولها همز = منفصل، وبعدها شدة أو سكون = لازم.

الأحكام في الوصل محسوبة داخل الآية بس؛ وآخر الآية بيتحسب على الوقف (عارض للسكون، لين، عوض، قلقلة كبرى).
رواية حفص عن عاصم من طريق الشاطبية."""
from functools import lru_cache

from . import quran

FATHA, DAMMA, KASRA = '\u064e', '\u064f', '\u0650'
SHADDA, JAZM = '\u0651', '\u06e1'          # الجزم (ۡ) هو السكون في رسم مصحف المدينة
SILENT = {'\u0652', '\u06e0'}               # الدائرة: حرف مكتوب ولا يُنطق (قالوا۟، أنا۠)
MADDA, DAGGER = '\u0653', '\u0670'
HAMZA_MARKS = {'\u0654', '\u0655'}
TANWEEN_IZHAR = {'\u064b', '\u064c', '\u064d'}
TANWEEN_HIDE = {'\u0657', '\u08f1', '\u0656'}   # ٗ فتحتان متتابعتان، ࣱ ضمتان، ٖ كسرتان
FATHATAN = {'\u064b', '\u0657'}
IQLAB = {'\u06e2', '\u06ed'}
SAKTA, IMALA, ISHMAM = '\u06dc', '\u065c', '\u06ec'
SMALL_WAW, SMALL_YEH = '\u06e5', '\u06e6'
TATWEEL, WASLA = '\u0640', '\u0671'
VOWELS = {FATHA, DAMMA, KASRA, SHADDA, JAZM} | TANWEEN_IZHAR | TANWEEN_HIDE
HAMZA_LETTERS = set('ءأإؤئ')
THROAT = set('ءأإؤئهعحغخ')
IKHFA = set('تثجدذزسشصضطظفقك')
QALQALA = set('قطبجد')
GROUPS = {'mutajanisayn': [set('تدط'), set('ثذظ'), set('بم')], 'mutaqaribayn': [set('لر'), set('قك')]}

# المفتاح، المجموعة، الاسم، تعريف مختصر (حفص من طريق الشاطبية)، مقال الشرح
RULES = [
    ('izhar', 'noon', 'الإظهار الحلقي', 'نون ساكنة أو تنوين بعدها حرف حلقي (ء هـ ع ح غ خ): تُنطق النون واضحة من غير غنة زائدة.', 'noon-sakinah-tanween-rules'),
    ('izhar_mutlaq', 'noon', 'الإظهار المطلق', 'نون ساكنة بعدها ياء أو واو في نفس الكلمة: تُظهر عشان المعنى مايلتبسش، وفي القرآن أربع كلمات بس: الدنيا وبنيان وقنوان وصنوان.', 'noon-sakinah-tanween-rules'),
    ('idgham_ghunna', 'noon', 'الإدغام بغنة', 'نون ساكنة أو تنوين في آخر كلمة، وأول الكلمة اللي بعدها ي أو ن أو م أو و: تدخل النون في الحرف مع غنة مقدار حركتين.', 'idgham-with-and-without-ghunnah'),
    ('idgham_no_ghunna', 'noon', 'الإدغام بغير غنة', 'نون ساكنة أو تنوين بعدها لام أو راء: تدخل النون في الحرف إدغامًا كاملًا من غير غنة.', 'idgham-with-and-without-ghunnah'),
    ('iqlab', 'noon', 'الإقلاب', 'نون ساكنة أو تنوين بعدها باء: تُقلب النون ميمًا مخفاة بغنة، وعلامتها ميم صغيرة في المصحف.', 'noon-sakinah-tanween-rules'),
    ('ikhfa', 'noon', 'الإخفاء الحقيقي', 'نون ساكنة أو تنوين بعدها حرف من حروف الإخفاء الخمسة عشر: تُنطق النون بين الإظهار والإدغام مع غنة.', 'noon-sakinah-tanween-rules'),
    ('izhar_shafawi', 'meem', 'الإظهار الشفوي', 'ميم ساكنة بعدها أي حرف غير الباء والميم: تُنطق الميم واضحة، وخصوصًا قبل الواو والفاء.', 'meem-sakinah-rules'),
    ('ikhfa_shafawi', 'meem', 'الإخفاء الشفوي', 'ميم ساكنة بعدها باء: تُخفى الميم بغنة.', 'meem-sakinah-rules'),
    ('idgham_shafawi', 'meem', 'الإدغام الشفوي', 'ميم ساكنة بعدها ميم متحركة: تُدغم الأولى في التانية بغنة (إدغام مثلين صغير).', 'meem-sakinah-rules'),
    ('ghunna', 'ghunna', 'الغنة المشددة', 'نون أو ميم مشددة: غنة كاملة مقدار حركتين.', 'ghunnah-five-levels'),
    ('qalqala_sughra', 'qalqala', 'القلقلة الصغرى', 'حرف من «قطب جد» ساكن في وسط الكلام: نبرة خفيفة عند نطقه.', 'qalqalah-rules'),
    ('qalqala_kubra', 'qalqala', 'القلقلة الكبرى', 'حرف من «قطب جد» في آخر الآية: لما تقف عليه بيسكن والقلقلة تبقى أوضح.', 'qalqalah-rules'),
    ('muttasil', 'madd', 'المد المتصل', 'حرف مد بعده همز في نفس الكلمة: يُمد 4 أو 5 حركات، و6 لو وقفت على الهمز.', 'madd-types-tajweed'),
    ('munfasil', 'madd', 'المد المنفصل', 'حرف مد في آخر كلمة وأول الكلمة اللي بعدها همز: يُمد 4 أو 5 حركات.', 'madd-types-tajweed'),
    ('lazim_muthaqqal', 'madd', 'المد اللازم الكلمي المثقل', 'حرف مد بعده حرف مشدد في نفس الكلمة: يُمد 6 حركات.', 'madd-types-tajweed'),
    ('lazim_mukhaffaf', 'madd', 'المد اللازم الكلمي المخفف', 'حرف مد بعده حرف ساكن غير مشدد في نفس الكلمة: يُمد 6 حركات.', 'madd-types-tajweed'),
    ('farq', 'madd', 'مد الفرق', 'همزة استفهام دخلت على همزة وصل في كلمة فيها «ال»: يُمد 6 حركات للتفريق بين الاستفهام والخبر.', 'madd-al-farq-aalthakarayn'),
    ('lazim_harfi', 'madd', 'المد اللازم الحرفي', 'في الحروف المقطعة أول السور، الحرف اللي اسمه تلات حروف وسطها حرف مد: يُمد 6 حركات.', 'madd-types-tajweed'),
    ('silah_kubra', 'madd', 'مد الصلة الكبرى', 'هاء الضمير بين متحركين وبعدها همز: تُمد 4 أو 5 حركات زي المنفصل.', 'ha-al-kinaya-rules'),
    ('silah_sughra', 'madd', 'مد الصلة الصغرى', 'هاء الضمير بين متحركين ومفيش بعدها همز: تُمد حركتين.', 'ha-al-kinaya-rules'),
    ('badal', 'madd', 'مد البدل', 'همز بعده حرف مد في نفس الكلمة: يُمد حركتين.', 'madd-al-badal'),
    ('arid', 'madd', 'المد العارض للسكون', 'حرف مد قبل آخر حرف في الآية: لما تقف بيسكن الأخير، فتمد 2 أو 4 أو 6 حركات.', 'madd-types-tajweed'),
    ('leen', 'madd', 'مد اللين', 'واو أو ياء ساكنة قبلها فتح قبل آخر حرف في الآية: يُمد عند الوقف 2 أو 4 أو 6 حركات.', 'madd-types-tajweed'),
    ('iwad', 'madd', 'مد العوض', 'تنوين فتح في آخر الآية: عند الوقف يتحول ألف تُمد حركتين.', 'madd-types-tajweed'),
    ('lam_shamsiya', 'lam', 'اللام الشمسية', 'لام «ال» بعدها حرف مشدد: تُكتب ولا تُنطق.', 'teaching-kids-lam-shamsiyya-qamariyya-simply'),
    ('lam_qamariya', 'lam', 'اللام القمرية', 'لام «ال» ساكنة بعدها حرف غير مشدد: تُنطق واضحة.', 'teaching-kids-lam-shamsiyya-qamariyya-simply'),
    ('mithlayn', 'idgham', 'إدغام المثلين الصغير', 'حرف ساكن بعده نفس الحرف متحرك: يُدغم الأول في التاني.', 'idgham-kamil-and-naqis'),
    ('mutajanisayn', 'idgham', 'إدغام المتجانسين', 'حرفين من مخرج واحد وصفاتهم مختلفة، الأول ساكن (زي الدال في التاء): يُدغم الأول في التاني.', 'idgham-mutajanisayn'),
    ('mutaqaribayn', 'idgham', 'إدغام المتقاربين', 'حرفين مخرجهم قريب، الأول ساكن (زي اللام في الراء): يُدغم الأول في التاني.', 'idgham-mutaqaribayn'),
    ('sakt', 'special', 'السكت', 'قطع الصوت زمنًا يسيرًا من غير نفس في الوصل، مكانه علامة السين الصغيرة. لحفص من الشاطبية 4 سكتات: «عوجا» و«مرقدنا» و«من راق» و«بل ران»، وفي «ماليه هلك» السكت أو الإدغام.', 'four-sakt-positions-hafs'),
    ('imala', 'special', 'الإمالة', 'نطق الفتحة قريبة من الكسرة: موضع واحد بس لحفص.', ''),
    ('ishmam', 'special', 'الإشمام', 'ضم الشفتين مع النطق عند إدغام النون في النون: موضع واحد لحفص.', ''),
    ('tasheel', 'special', 'التسهيل', 'نطق الهمزة التانية بين الهمزة والألف: موضع واحد لحفص.', ''),
]
RULE = {r[0]: r for r in RULES}
GROUP_NAMES = [
    ('noon', 'أحكام النون الساكنة والتنوين'), ('meem', 'أحكام الميم الساكنة'), ('ghunna', 'الغنة'),
    ('madd', 'المدود'), ('qalqala', 'القلقلة'), ('lam', 'اللام الشمسية والقمرية'),
    ('idgham', 'الإدغام في غير النون والميم'), ('special', 'كلمات لها قراءة خاصة لحفص'),
]


def _is_base(ch):
    return '\u0621' <= ch <= '\u064a' or ch in (WASLA, SMALL_WAW, SMALL_YEH)


def units(token):
    """الكلمة ← [(الحرف، علاماته)]؛ التطويل (ـ) بيتعامل كحامل للألف الخنجرية والهمزة"""
    out = []
    for ch in token:
        if _is_base(ch):
            out.append([ch, ''])
        elif out:
            out[-1][1] += ch
    return [(c, m) for c, m in out]


def _vowelled(m):
    return bool(VOWELS & set(m))


def _silent(u):
    return bool(SILENT & set(u[1]))


def _hamza(u):
    return u[0] in HAMZA_LETTERS or bool(HAMZA_MARKS & set(u[1]))   # ـٔ وكمان يِٕ في «تلقايِٕ»


def _pronounced(us):
    """الحروف اللي بتتنطق بترتيبها (من غير التطويل الفاضي والحروف اللي عليها دائرة)"""
    return [(i, u) for i, u in enumerate(us) if not _silent(u) and not (u[0] == TATWEEL and not (set(u[1]) & ({DAGGER} | HAMZA_MARKS)))]


def _clean(token):
    return ''.join(ch for ch in token if not ('\u06d6' <= ch <= '\u06db') and ch not in '\u06de\u06e9').strip()


def _letters_only(token):
    """الحروف المقطعة: كلمة مفيهاش ولا حركة (الٓمٓ، طه، كٓهيعٓصٓ)"""
    us = units(token)
    return bool(us) and all(not _vowelled(m) for _, m in us) and not any(c == WASLA for c, _ in us)


def analyze_verse(s, a, text):
    """[(المفتاح، رقم الكلمة، النص المعروض)] + [(وصف مشكلة)] لأي حالة الرسم مايطابقش قاعدة معروفة"""
    toks = [t for t in text.split() if any(_is_base(c) and c != TATWEEL for c in t)]
    U = [units(t) for t in toks]
    P = [_pronounced(us) for us in U]
    last = len(toks) - 1
    hits, odd = [], []

    def add(key, ti, cross=False):
        shown = _clean(toks[ti]) + (' ' + _clean(toks[ti + 1]) if cross and ti < last else '')
        hits.append((key, ti, shown))

    def first(ti):
        return P[ti][0][1] if ti <= last and P[ti] else None

    def after(ti, k):
        """الحرف المنطوق اللي بعد الحرف رقم k في الكلمة ti: (الحرف، في نفس الكلمة؟)"""
        seq = [u for i, u in P[ti] if i > k]
        if seq:
            return seq[0], True
        nxt = first(ti + 1) if ti < last else None
        return nxt, False

    def end_index(ti):
        return P[ti][-1][0] if P[ti] else -1

    letters_verse = a <= 2 and toks and _letters_only(toks[0])
    for ti, us in enumerate(U):
        if letters_verse and _letters_only(toks[ti]):
            for c, m in us:
                if MADDA in m:
                    add('lazim_harfi', ti)
            continue
        tok_end = end_index(ti)
        for k, (c, m) in enumerate(us):
            ms = set(m)
            if _silent((c, m)):
                continue
            nxt, same = after(ti, k)
            # النون الساكنة والتنوين
            if c == 'ن' and SHADDA in ms:
                add('ghunna', ti)
            elif c == 'ن' and IQLAB & ms:
                add('iqlab', ti, cross=not same)
            elif c == 'ن' and JAZM in ms and nxt:
                if nxt[0] in THROAT or _hamza(nxt):
                    add('izhar', ti, cross=not same)
                elif same and nxt[0] in 'يو':
                    add('izhar_mutlaq', ti)
                elif SAKTA not in ms:
                    odd.append(f'{s}:{a} نون ساكنة ظاهرة قبل {nxt[0]}: {toks[ti]}')
            elif c == 'ن' and not _vowelled(m) and nxt:
                _hidden_noon(add, odd, s, a, toks, ti, nxt, same)
            tanween = (TANWEEN_IZHAR | TANWEEN_HIDE) & ms or (c != 'ن' and IQLAB & ms)
            if tanween and ti < last:
                nx = first(ti + 1)
                if IQLAB & ms:
                    add('iqlab', ti, cross=True)
                elif nx and nx[0] == WASLA:
                    pass   # التنوين قبل همزة الوصل بيتكسر للتخلص من التقاء الساكنين
                elif TANWEEN_IZHAR & ms:
                    if nx and (nx[0] in THROAT or _hamza(nx)):
                        add('izhar', ti, cross=True)
                    else:
                        odd.append(f'{s}:{a} تنوين متراكب قبل {nx and nx[0]}: {toks[ti]}')
                elif nx:
                    _hidden_noon(add, odd, s, a, toks, ti, nx, False)
            # الميم الساكنة والمشددة
            if c == 'م' and SHADDA in ms:
                add('ghunna', ti)
            elif c == 'م' and JAZM in ms and nxt:
                if nxt[0] in 'بم':
                    odd.append(f'{s}:{a} ميم ساكنة ظاهرة قبل {nxt[0]}: {toks[ti]}')
                else:
                    add('izhar_shafawi', ti, cross=not same)
            elif c == 'م' and not _vowelled(m) and nxt:
                if nxt[0] == 'ب':
                    add('ikhfa_shafawi', ti, cross=not same)
                elif nxt[0] == 'م' and SHADDA in nxt[1]:
                    add('idgham_shafawi', ti, cross=not same)
                else:
                    odd.append(f'{s}:{a} ميم من غير سكون قبل {nxt[0]}: {toks[ti]}')
            # القلقلة الصغرى (الكبرى بتتحسب في آخر الآية)
            if c in QALQALA and JAZM in ms and not (ti == last and k == tok_end):
                add('qalqala_sughra', ti)
            # اللام الشمسية والقمرية: «ال»، وكمان «لِلـ» اللي ألفها اتحذفت (للمتقين، للناس).
            # الرسم بيكتب «الذين، الليل، التي» بلام واحدة مشددة، ولفظ الجلالة مش من الأمثلة.
            art = c == 'ل' and k and (us[k - 1][0] == WASLA or (
                us[k - 1][0] == 'ل' and KASRA in us[k - 1][1] and (k == 1 or (k == 2 and us[0][0] in 'وف'))))
            if art:
                nl = us[k + 1] if k + 1 < len(us) else None
                jalala = nl and ((nl[0] == 'ه' and SHADDA in ms) or (
                    nl[0] == 'ل' and SHADDA in nl[1] and k + 2 < len(us) and us[k + 2][0] == 'ه'))
                if JAZM in ms:
                    add('lam_qamariya', ti)
                elif not jalala and (SHADDA in ms or (not _vowelled(m) and nl and SHADDA in nl[1])):
                    add('lam_shamsiya', ti)
            # المدود بعلامة المد
            if MADDA in ms:
                _madd(add, odd, s, a, toks, U, P, ti, k, last)
            # البدل والصلة الصغرى
            if _hamza((c, m)) and k + 1 < len(us):
                nc, nm = us[k + 1]
                if not _vowelled(nm) and MADDA not in nm and not _silent((nc, nm)):
                    if (FATHA in ms and nc == 'ا') or (DAMMA in ms and nc in ('و', SMALL_WAW)) or (KASRA in ms and nc in ('ي', SMALL_YEH)):
                        add('badal', ti)
            if c == 'ه' and k + 1 < len(us) and us[k + 1][0] in (SMALL_WAW, SMALL_YEH) and MADDA not in us[k + 1][1] and ti < last:
                add('silah_sughra', ti)
        # الإدغام في غير النون والميم (آخر الكلمة في أول اللي بعدها)
        if ti < last and P[ti]:
            c, m = P[ti][-1][1]
            nx = first(ti + 1)
            if c not in 'نماويىل' + TATWEEL + WASLA and not _vowelled(m) and nx and SHADDA in nx[1]:
                kind = _pair(c, nx[0])
                if kind:
                    add(kind, ti, cross=True)
                else:
                    odd.append(f'{s}:{a} إدغام {c} في {nx[0]}: {toks[ti]} {toks[ti + 1]}')
            elif c == 'ل' and not _vowelled(m) and nx and SHADDA in nx[1] and nx[0] in 'لر':
                add('mithlayn' if nx[0] == 'ل' else 'mutaqaribayn', ti, cross=True)
        # إدغام داخل الكلمة (زي نخلقكّم)
        for (i1, u1), (i2, u2) in zip(P[ti], P[ti][1:]):
            if u1[0] in 'قك' and not _vowelled(u1[1]) and SHADDA in u2[1] and _pair(u1[0], u2[0]):
                add(_pair(u1[0], u2[0]), ti)
        if SAKTA in toks[ti] and P[ti] and SAKTA in P[ti][-1][1][1]:
            add('sakt', ti, cross=True)
        if IMALA in toks[ti]:
            add('imala', ti)
        if ISHMAM in toks[ti]:
            add('ishmam' if (s, a) == (12, 11) else 'tasheel', ti)
    _waqf(add, U, P, toks, last)
    return hits, odd


def _hidden_noon(add, odd, s, a, toks, ti, nxt, same):
    if SHADDA in nxt[1] and nxt[0] in 'نم':
        add('idgham_ghunna', ti, cross=not same)
    elif nxt[0] in 'يو' and not same:
        add('idgham_ghunna', ti, cross=True)
    elif SHADDA in nxt[1] and nxt[0] in 'لر':
        add('idgham_no_ghunna', ti, cross=not same)
    elif nxt[0] in IKHFA:
        add('ikhfa', ti, cross=not same)
    else:
        odd.append(f'{s}:{a} نون مخفية قبل {nxt[0]}: {toks[ti]}')


def _pair(c1, c2):
    if c1 == c2:
        return 'mithlayn'
    for kind, groups in GROUPS.items():
        if any(c1 in g and c2 in g for g in groups):
            return kind
    return ''


def _madd(add, odd, s, a, toks, U, P, ti, k, last):
    us = U[ti]
    c, m = us[k]
    if c in (SMALL_WAW, SMALL_YEH):
        nx = P[ti + 1][0][1] if ti < last and P[ti + 1] else None
        if nx and _hamza(nx):
            add('silah_kubra', ti, cross=True)
        elif ti < last:
            odd.append(f'{s}:{a} صلة بعلامة مد من غير همز بعدها: {toks[ti]}')
        return
    later = [u for i, u in P[ti] if i > k]
    if c in HAMZA_LETTERS and later and not _hamza(later[0]):
        # «أٓ» = همزة بعدها ألف (الآخرة، الآيات، لآدم): مد بدل، إلا لو بعدها سكون أو شدة يبقى لازم
        n0 = later[0]
        add('lazim_muthaqqal' if SHADDA in n0[1] else 'lazim_mukhaffaf' if JAZM in n0[1] else 'badal', ti)
        return
    if later:
        n0 = later[0]
        # يَٰٓأيها، هَٰٓأنتم، وهَٰٓؤلاء: ياء النداء وهاء التنبيه كلمة لوحدها، فالمد منفصل حكمي مش متصل
        hukmi = (DAGGER in m and k >= 1 and us[k - 1][0] in 'يه' and FATHA in us[k - 1][1]
                 and (k == 1 or (k == 2 and us[0][0] in 'وف')))
        if us[0][0] == 'ء' and k == 1 and c == 'ا' and n0[0] == 'ل':
            add('farq', ti)
        elif _hamza(n0):
            add('munfasil' if hukmi else 'muttasil', ti)
        elif SHADDA in n0[1]:
            add('lazim_muthaqqal', ti)
        elif JAZM in n0[1]:
            add('lazim_mukhaffaf', ti)
        else:
            odd.append(f'{s}:{a} علامة مد قبل {n0[0]}: {toks[ti]}')
    elif ti < last:
        nx = P[ti + 1][0][1] if P[ti + 1] else None
        if nx and _hamza(nx):
            add('munfasil', ti, cross=True)
        else:
            odd.append(f'{s}:{a} علامة مد آخر الكلمة من غير همز بعدها: {toks[ti]}')


def _waqf(add, U, P, toks, last):
    """أحكام الوقف على آخر الآية: قلقلة كبرى، عوض، عارض للسكون، لين"""
    if last < 0 or not P[last] or _letters_only(toks[last]):
        return
    seq = [u for _, u in P[last]]
    end = seq[-1]
    prev = seq[-2] if len(seq) > 1 else None
    if end[0] in 'اى' and not _vowelled(end[1]) and prev and (FATHATAN & set(prev[1]) or (FATHA in prev[1] and IQLAB & set(prev[1]))):
        add('iwad', last)
        return
    if FATHATAN & set(end[1]) and end[0] != 'ة':
        add('iwad', last)
        return
    if end[0] in QALQALA:
        add('qalqala_kubra', last)
    if not prev or end[0] in 'اىة' or MADDA in prev[1]:
        return
    before = seq[-3] if len(seq) > 2 else None
    pm = set(prev[1])
    if DAGGER in pm or (prev[0] == 'ا' and not _vowelled(prev[1])):
        add('arid', last)
    elif prev[0] == 'و' and not _vowelled(prev[1]) and before and DAMMA in before[1]:
        add('arid', last)
    elif prev[0] == 'ي' and not _vowelled(prev[1]) and before and KASRA in before[1]:
        add('arid', last)
    elif prev[0] in 'وي' and JAZM in pm and before and FATHA in before[1]:
        add('leen', last)


@lru_cache(maxsize=128)
def surah_rules(n):
    """{المفتاح: [(رقم الآية، النص المعروض)]} لكل الأحكام في السورة + قائمة الحالات الغريبة"""
    found, odd = {}, []
    for a, text in quran.verses(n):
        hits, bad = analyze_verse(n, a, text)
        odd += bad
        for key, _, shown in hits:
            found.setdefault(key, []).append((a, shown))
    return found, odd


def summary(n, per_rule=12):
    """للقالب: المجموعات بالترتيب، وكل حكم بعدده وأمثلته"""
    found, _ = surah_rules(n)
    groups = []
    for g, title in GROUP_NAMES:
        rows = []
        for key, grp, name, desc, slug in RULES:
            if grp != g or key not in found:
                continue
            items = found[key]
            rows.append({'key': key, 'name': name, 'desc': desc, 'slug': slug, 'count': len(items),
                         'examples': items[:per_rule], 'more': max(0, len(items) - per_rule)})
        if rows:
            groups.append({'key': g, 'title': title, 'rows': rows, 'count': sum(r['count'] for r in rows)})
    return groups


def counts(n):
    found, _ = surah_rules(n)
    by_group = {}
    for key, items in found.items():
        by_group[RULE[key][1]] = by_group.get(RULE[key][1], 0) + len(items)
    return by_group


def dedicated_articles():
    """{رقم السورة: (رابط، عنوان)} للمقالات اللي عنوانها «أحكام التجويد في سورة X»: صفحة الاستخراج
    بتاعة السورة دي بتبقى noindex وبتشاور على المقال عشان ماتنافسوش في جوجل"""
    from django.core.cache import cache
    data = cache.get('tajweed:dedicated:v1')
    if data is None:
        from django.urls import reverse
        from blog.models import Post
        data = {}
        qs = Post.objects.filter(status='published', title__startswith='أحكام التجويد في سورة').values_list('slug', 'title')
        for slug, title in qs:
            hit = quran.surah_from_title(title.split(':')[0])
            if hit and hit[0] not in data:
                data[hit[0]] = (reverse('blog_detail', args=[slug]), title)
        cache.set('tajweed:dedicated:v1', data, 6 * 3600)
    return data


def places(n):
    """«موضع واحد، موضعين، 3 مواضع، 11 موضعًا» بالعامية: 11 موضع"""
    n = int(n)
    if n == 1:
        return 'موضع واحد'
    if n == 2:
        return 'موضعين'
    if 3 <= n <= 10:
        return f'{n} مواضع'
    return f'{n} موضع'


def page_text(n):
    """العنوان الفرعي والوصف لصفحة السورة، من أعداد الأحكام فيها"""
    meta = quran.index()[int(n) - 1]
    c = counts(n)
    parts = [f'{places(c[g])} {label}' for g, label in (
        ('noon', 'للنون الساكنة والتنوين'), ('meem', 'للميم الساكنة'), ('madd', 'للمدود'), ('qalqala', 'للقلقلة')) if c.get(g)]
    lead = (f'سورة {meta["name"]} ({quran.ayat_text(meta["count"])}) فيها ' + '، و'.join(parts)
            + '. استخرجناها كلها من نص المصحف برواية حفص عن عاصم، وتحت كل حكم أمثلته من السورة برقم الآية.')
    desc = (f'استخراج أحكام التجويد في سورة {meta["name"]} برواية حفص بالأمثلة: النون الساكنة والتنوين والميم الساكنة '
            f'والمدود والقلقلة واللام الشمسية والقمرية، مع رقم كل آية.')
    if len(desc) > 160:
        desc = desc[:157].rsplit(' ', 1)[0] + '…'
    return lead, desc
