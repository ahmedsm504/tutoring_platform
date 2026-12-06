"""ألعاب ركن الأطفال الجديدة (/kids/games/) + تحدي اليوم + مستويات وأوسمة «مدرسة العجمي للأطفال» (/kids/school/).

- أكمل الآية: آيات من السور القصيرة بنص المصحف، والطفل يختار آخر كلمة من 3 كلمات (كلها من أواخر آيات نفس السورة).
- صِل الكلمة بمعناها: كلمات قرآنية بمعانيها المختصرة من كتب التفسير الميسّرة.
- بطاقات الذاكرة: قلب البطاقات ولاقِ كل زوج (النبي ومعجزته، السورة وكلمة منها).
- تحدي اليوم: 5 أسئلة من بنك الأسئلة الدينية، نفس الأسئلة لكل الناس في نفس اليوم، والطفل يبني سلسلة أيام.
كل لعبة بنجوم (حتى 3) في نفس مخزن نجوم ركن الأطفال. التحدي اليومي برا النجوم (عشان أقصى النجوم يفضل ثابت)، وليه أوسمته."""
import random
import re
from datetime import date
from functools import lru_cache

from . import quran

WAQF = re.compile('[ۖ-ۜ۞۩]')
# الفاتحة وكل جزء عمّ (من الناس للنبأ) والملك
COMPLETE_SURAHS = [1] + list(range(114, 77, -1)) + [67]

MATCH_SETS = [
    ('الفيل', [('أبابيل', 'جماعات متتابعة من الطير'), ('سجيل', 'طين متحجّر صلب'), ('عصف مأكول', 'ورق زرع أكلته الدواب'),
               ('تضليل', 'ضياع وبطلان')]),
    ('قريش', [('إيلاف', 'الألفة والاعتياد'), ('رحلة الشتاء والصيف', 'رحلتا التجارة إلى اليمن والشام'), ('هذا البيت', 'الكعبة'),
              ('آمنهم من خوف', 'أعطاهم الأمان')]),
    ('الكوثر', [('الكوثر', 'نهر في الجنة أعطاه الله للنبي ﷺ'), ('وانحر', 'واذبح الأضحية لله'), ('شانئك', 'مُبغِضك'),
                ('الأبتر', 'المقطوع من كل خير')]),
    ('الماعون', [('يدعّ اليتيم', 'يدفعه بقسوة'), ('ساهون', 'غافلون عن صلاتهم'), ('يراءون', 'يعملون ليراهم الناس'),
                 ('الماعون', 'ما يُعار من أدوات البيت')]),
    ('العصر', [('العصر', 'الزمن والدهر'), ('خُسر', 'خسارة'), ('تواصوا', 'أوصى بعضهم بعضًا'),
               ('الصبر', 'حبس النفس على طاعة الله')]),
    ('الفلق', [('الفلق', 'الصبح'), ('غاسق إذا وقب', 'الليل إذا أظلم'), ('النفاثات في العقد', 'الساحرات ينفثن في العُقد'),
               ('حاسد', 'من يتمنى زوال النعمة عن غيره')]),
    ('الناس', [('الوسواس', 'الشيطان الذي يوسوس'), ('الخنّاس', 'الذي يختفي عند ذكر الله'), ('الجِنّة', 'الجن'),
               ('صدور الناس', 'قلوبهم')]),
    ('المسد', [('تبّت', 'خسرت وهلكت'), ('ما أغنى عنه', 'ما نفعه'), ('حمالة الحطب', 'كانت تحمل الشوك وتؤذي النبي ﷺ'),
               ('مسد', 'حبل من ليف مفتول')]),
    ('الإخلاص', [('أحد', 'واحد لا شريك له'), ('الصمد', 'الذي تحتاج إليه كل المخلوقات'), ('كفوًا', 'مثيلًا ونظيرًا'),
                 ('لم يلد', 'ليس له ولد')]),
    ('التين', [('البلد الأمين', 'مكة المكرمة'), ('طور سينين', 'جبل الطور الذي كلّم الله عليه موسى'),
               ('أحسن تقويم', 'أحسن صورة وخلقة'), ('غير ممنون', 'غير مقطوع')]),
    ('الضحى', [('الضحى', 'أول النهار حين ترتفع الشمس'), ('سجى', 'سكن وأظلم'), ('ما ودّعك', 'ما تركك'), ('عائلًا', 'فقيرًا')]),
    ('الزلزلة', [('أثقالها', 'ما في بطنها من الموتى'), ('أشتاتًا', 'متفرقين'), ('مثقال ذرة', 'وزن أصغر شيء'),
                 ('أوحى لها', 'أمرها')]),
    ('النصر', [('نصر الله', 'عون الله وتأييده'), ('الفتح', 'فتح مكة'), ('أفواجًا', 'جماعات بعد جماعات'),
               ('توّابًا', 'كثير قبول التوبة')]),
    ('الشرح', [('نشرح', 'نوسّع'), ('وزرك', 'الحِمل الثقيل عليك'), ('أنقض ظهرك', 'أثقله'), ('فانصب', 'فاجتهد في العبادة')]),
    ('القدر', [('ليلة القدر', 'ليلة الشرف والعظمة'), ('الروح', 'جبريل عليه السلام'), ('مطلع الفجر', 'طلوع الفجر'),
               ('سلام هي', 'أمن وخير كلها')]),
    ('العاديات', [('العاديات', 'الخيل تجري سريعًا'), ('ضبحًا', 'صوت أنفاسها وهي تجري'), ('الموريات قدحًا', 'تُخرج الشرر بحوافرها'),
                  ('نقعًا', 'غبارًا')]),
    ('القارعة', [('القارعة', 'يوم القيامة يقرع القلوب بهوله'), ('الفراش المبثوث', 'الفراش المتفرّق'),
                 ('العهن المنفوش', 'الصوف المنفوش'), ('هاوية', 'النار')]),
    ('التكاثر', [('ألهاكم', 'شغلكم'), ('التكاثر', 'التفاخر بكثرة المال والأولاد'), ('زرتم المقابر', 'متّم ودُفنتم'),
                 ('النعيم', 'كل ما أنعم الله به عليكم')]),
    ('الهمزة', [('ويل', 'عذاب وهلاك'), ('الحطمة', 'النار تحطّم ما يُلقى فيها'), ('مؤصدة', 'مُغلقة'), ('عمد ممدّدة', 'أعمدة طويلة')]),
]

MEMORY_BOARDS = [
    ('anbiya', 'الأنبياء وقصصهم', [('نوح', 'السفينة'), ('يونس', 'الحوت'), ('صالح', 'الناقة'), ('موسى', 'العصا'),
                                     ('سليمان', 'كلام النملة'), ('إبراهيم', 'النار بردًا وسلامًا'), ('يوسف', 'البئر'), ('داود', 'الحديد')]),
    ('surahs', 'السورة وكلمة منها', [('الفيل', 'أبابيل'), ('قريش', 'رحلة الشتاء والصيف'), ('الفلق', 'النفاثات في العقد'),
                                     ('المسد', 'حمالة الحطب'), ('الإخلاص', 'الصمد'), ('الكوثر', 'إنا أعطيناك'),
                                     ('العصر', 'لفي خسر'), ('النصر', 'نصر الله والفتح')]),
    ('arkan', 'أركان الإسلام والإيمان', [('الشهادتان', 'لا إله إلا الله محمد رسول الله'), ('الصلوات المفروضة', 'خمس في اليوم والليلة'),
                                       ('الزكاة', 'حق في المال للفقراء'), ('الصيام', 'شهر رمضان'),
                                       ('الحج', 'مرة في العمر لمن استطاع'), ('أركان الإيمان', 'ستة'),
                                       ('أركان الإسلام', 'خمسة'), ('الإحسان', 'أن تعبد الله كأنك تراه')]),
    ('quran', 'حقائق عن القرآن', [('أطول سورة', 'البقرة'), ('أقصر سورة', 'الكوثر'), ('أعظم آية', 'آية الكرسي'),
                                  ('تعدل ثلث القرآن', 'الإخلاص'), ('أعظم سورة', 'الفاتحة'), ('سورة بلا بسملة', 'التوبة'),
                                  ('فيها البسملة مرتين', 'النمل'), ('عدد سور القرآن', '114')]),
    ('books', 'الكتب والشهور', [('التوراة', 'موسى'), ('الإنجيل', 'عيسى'), ('الزبور', 'داود'), ('القرآن', 'محمد ﷺ'),
                                ('رمضان', 'الصيام'), ('ذو الحجة', 'الحج'), ('محرم', 'عاشوراء'), ('شوال', 'عيد الفطر')]),
]


MEMORY_BOARDS_EN = [
    ('anbiya', 'Prophets and their stories', [('Nuh', 'The ark'), ('Yunus', 'The whale'), ('Salih', 'The she-camel'), ('Musa', 'The staff'),
                                              ('Sulayman', 'The talking ant'), ('Ibrahim', 'The cool fire'), ('Yusuf', 'The well'), ('Dawud', 'Soft iron')]),
    ('quran', 'Quran facts', [('Longest surah', 'Al-Baqarah'), ('Shortest surah', 'Al-Kawthar'), ('Greatest verse', 'Ayat Al-Kursi'),
                              ('Equal to a third of the Quran', 'Al-Ikhlas'), ('Greatest surah', 'Al-Fatihah'), ('No Bismillah', 'At-Tawbah'),
                              ('Bismillah twice', 'An-Naml'), ('Number of surahs', '114')]),
    ('books', 'Books and months', [('Torah', 'Musa'), ('Gospel', 'Isa'), ('Psalms', 'Dawud'), ('Quran', 'Muhammad ﷺ'),
                                   ('Ramadan', 'Fasting'), ('Dhul-Hijjah', 'Hajj'), ('Muharram', 'Ashura'), ('Shawwal', 'Eid al-Fitr')]),
]


def _norm(w):
    from courses.tajweed import norm
    return norm(w)


@lru_cache(maxsize=None)
def complete_game(lang='ar'):
    """لكل سورة: حتى 5 آيات، كل آية من غير آخر كلمة، و3 اختيارات من أواخر آيات نفس السورة (مختلفة في النطق)"""
    idx = quran.index()
    out = []
    for s in COMPLETE_SURAHS:
        verses = [(a, t.split()) for a, t in quran.verses(s)]
        ends = {}
        for a, toks in verses:
            w = WAQF.sub('', toks[-1])
            ends.setdefault(_norm(w), w)
        if len(ends) < 3:
            continue
        rnd = random.Random(f'complete-{s}')
        picks = verses if len(verses) <= 5 else [verses[round(i * (len(verses) - 1) / 4)] for i in range(5)]
        qs, seen = [], set()
        for a, toks in picks:
            if a in seen or len(toks) < 2:
                continue
            seen.add(a)
            right = WAQF.sub('', toks[-1])
            wrong = [w for k, w in ends.items() if k != _norm(right)]
            opts = [right] + rnd.sample(wrong, 2)
            rnd.shuffle(opts)
            qs.append({'a': a, 'stem': ' '.join(toks[:-1]), 'options': opts, 'answer': opts.index(right)})
        name = idx[s - 1]['name']
        if lang == 'en':
            from core.en_content import SURAH_EN
            name = SURAH_EN[s - 1][0]
        out.append({'id': f'complete-{s}', 's': s, 'name': name, 'qs': qs})
    return out


@lru_cache(maxsize=None)
def match_game():
    return [{'id': f'match-{i}', 'name': name, 'pairs': [{'w': w, 'm': m} for w, m in pairs]} for i, (name, pairs) in enumerate(MATCH_SETS)]


@lru_cache(maxsize=None)
def memory_game(lang='ar'):
    boards = MEMORY_BOARDS_EN if lang == 'en' else MEMORY_BOARDS
    return [{'id': f'memory-{k}', 'title': title, 'pairs': [[a, b] for a, b in pairs]} for k, title, pairs in boards]


def max_stars(lang='ar'):
    if lang == 'en':
        return 3 * (len(complete_game('en')) + len(MEMORY_BOARDS_EN))
    return 3 * (len(complete_game()) + len(MATCH_SETS) + len(MEMORY_BOARDS))


def daily(today=None, lang='ar'):
    """تحدي اليوم: 5 أسئلة من بنك الأسئلة (من غير مواسم)، ثابتة لليوم كله"""
    from . import qbank
    today = today or date.today()
    pool = [(t['slug'], q) for t in qbank.topics(lang) if not t.get('season') for q in t['questions']]
    rnd = random.Random(f'daily-{today.isoformat()}')
    picked = rnd.sample(pool, 5)
    return {'day': today.isoformat(), 'qs': [{'q': q['q'], 'options': q['options'], 'answer': q['answer'], 'why': q['why'],
                                             'topic': slug} for slug, q in picked]}


# مستويات مدرسة العجمي (حسب مجموع النجوم)
LEVELS = [(0, '🌱', 'برعم'), (15, '🌿', 'غصن صغير'), (40, '🌸', 'زهرة القرآن'), (80, '⭐', 'نجم صغير'), (140, '📖', 'قارئ نشيط'),
          (220, '🏅', 'حافظ صغير'), (320, '🥇', 'فارس القرآن'), (450, '👑', 'نجم مدرسة العجمي')]


def school_config():
    """أقسام مدرسة العجمي وأوسمتها: كل وسام = قسم، يتفتح لما الطفل يجمع 80% من نجوم القسم"""
    from . import kids_activities as ka, kids_stories as ks, qbank
    stories = ks.stories()
    cats = [
        ('anbiya', '📜', 'قصص الأنبياء', '/kids/#anbiya', [s['id'] for s in stories if s['section'] == 'anbiya'], 'stars'),
        ('qasas', '📚', 'حكايات القرآن والسيرة', '/kids/#qasas', [s['id'] for s in stories if s['section'] != 'anbiya'], 'stars'),
        ('surahs', '🌟', 'مسابقة السور', '/kids/surahs/', [s['id'] for s in ks.surah_sets()], 'stars'),
        ('adab', '🌷', 'آداب الطفل المسلم', '/kids/adab/', [a['id'] for a in ka.adab()], 'stars'),
        ('adhkar', '🤲', 'أسئلة الأذكار', '/kids/adhkar/', [a['id'] for a in ka.adhkar_quiz()], 'stars'),
        ('order', '🧩', 'رتّب الآيات', '/kids/games/#order', [f'order-{s}' for s in ka.ORDER_SURAHS], 'stars'),
        ('guess', '🔍', 'خمّن النبي', '/kids/games/#guess', [g['id'] for g in ka.prophet_game()], 'stars'),
        ('complete', '✍️', 'أكمل الآية', '/kids/games/#complete', [g['id'] for g in complete_game()], 'stars'),
        ('match', '🔗', 'صِل الكلمة بمعناها', '/kids/games/#match', [g['id'] for g in match_game()], 'stars'),
        ('memory', '🃏', 'بطاقات الذاكرة', '/kids/games/#memory', [g['id'] for g in memory_game()], 'stars'),
    ]
    for t in qbank.topics():
        rounds = sorted({q['round'] for q in t['questions']}, key=lambda r: int(r.rsplit('r', 1)[1]))
        cats.append((f'qb-{t["slug"]}', t['emoji'], f'أسئلة {t["short"]}', t['url'], rounds, 'stars'))
    return {'levels': [{'min': m, 'icon': i, 'name': n} for m, i, n in LEVELS],
            'cats': [{'key': k, 'icon': i, 'title': t, 'url': u, 'ids': ids} for k, i, t, u, ids, _ in cats],
            'streaks': [{'key': 'daily7', 'icon': '🔥', 'title': 'تحدي اليوم 7 أيام متتالية', 'store': 'daily', 'days': 7},
                        {'key': 'daily30', 'icon': '🏆', 'title': 'تحدي اليوم 30 يومًا', 'store': 'daily', 'days': 30, 'total': True},
                        {'key': 'adhkar7', 'icon': '🤲', 'title': 'الأذكار 7 أيام متتالية', 'store': 'adhkar', 'days': 7}]}
