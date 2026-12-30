"""مكتبة أوراق العمل للطباعة (/kids/worksheets/): صفحات HTML بتتطبع على A4 (أو تتحفظ PDF من المتصفح).

نوعين:
- أوراق عامة: تتبّع الحروف، أشكال الحرف، جدول الصلاة، جدول الأذكار، متابعة حفظ جزء عمّ، ورد رمضان.
- ورقة عمل لكل سورة من أجزاء عمّ وتبارك وقد سمع + الفاتحة: نص السورة بالمصحف، «أكمل الكلمة الناقصة» من بنك كلمات،
  أسئلة عن السورة (عدد الآيات، مكية أم مدنية، قبلها وبعدها في المصحف)، وأسئلة مسابقة السور لو موجودة،
  وورقة الإجابات. كل حاجة متولدة من نص المصحف نفسه، فمفيش كلمة مكتوبة غلط."""
import random
import re
from functools import lru_cache

from . import quran

LETTERS = 'ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي'.split()
# اسم الحرف للأطفال
LETTER_NAMES = ['ألف', 'باء', 'تاء', 'ثاء', 'جيم', 'حاء', 'خاء', 'دال', 'ذال', 'راء', 'زاي', 'سين', 'شين', 'صاد', 'ضاد', 'طاء', 'ظاء',
                'عين', 'غين', 'فاء', 'قاف', 'كاف', 'لام', 'ميم', 'نون', 'هاء', 'واو', 'ياء']
NON_JOINING = set('ادذرزو')  # الحروف اللي مبتتوصلش باللي بعدها
ZWJ = '\u200d'
WAQF = re.compile('[\u06D6-\u06DC\u06DE\u06E9]')
PRAYERS = ['الفجر', 'الظهر', 'العصر', 'المغرب', 'العشاء']
DAYS = ['السبت', 'الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة']

GENERAL = [
    dict(slug='arabic-letters-tracing', kind='letters', emoji='✏️', title='تتبّع الحروف الهجائية',
         seo_title='ورقة عمل تتبع الحروف الهجائية للأطفال للطباعة (28 حرفًا) PDF',
         description='ورقة عمل للأطفال لتتبّع الحروف الهجائية الـ28 وكتابتها وتلوينها، جاهزة للطباعة أو الحفظ PDF مجانًا.',
         intro='كل حرف مكتوب مفرّغًا ليتتبّعه الطفل بالقلم ويلوّنه، ثم يكتبه وحده في المربع بجانبه.'),
    dict(slug='arabic-letter-forms', kind='forms', emoji='🔤', title='أشكال الحرف في أول الكلمة ووسطها وآخرها',
         seo_title='ورقة عمل أشكال الحروف العربية في أول ووسط وآخر الكلمة للطباعة',
         description='جدول أشكال الحروف الهجائية في أول الكلمة ووسطها وآخرها، وورقة تدريب يكتب فيها الطفل كل شكل بنفسه. للطباعة مجانًا.',
         intro='الحرف العربي يتغير شكله حسب مكانه في الكلمة. الصفحة الأولى جدول للمراجعة، والثانية يكتب فيها الطفل الأشكال بنفسه.'),
    dict(slug='prayer-chart', kind='prayer', emoji='🕌', title='جدول الصلاة الأسبوعي للأطفال',
         seo_title='جدول الصلاة الأسبوعي للأطفال للطباعة: الصلوات الخمس بالنجوم',
         description='جدول الصلاة للأطفال للطباعة: ورقة متابعة أسبوعية للصلوات الخمس بالنجوم، مع خانة للسنن وصلاة الجماعة، تعلّقها في البيت ويلوّن الطفل نجمة لكل صلاة.',
         intro='يلوّن الطفل نجمة لكل صلاة صلّاها في وقتها، وفي آخر الأسبوع يعد نجومه. علّقه على الثلاجة أو بجانب سريره.'),
    dict(slug='adhkar-chart', kind='adhkar', emoji='🤲', title='جدول الأذكار اليومية للأطفال',
         seo_title='جدول الأذكار اليومية للأطفال للطباعة: أذكار الصباح والطعام والنوم',
         description='جدول أسبوعي للأطفال بالأذكار اليومية (الاستيقاظ والصباح والطعام والخروج والنوم) بمصادرها، يعلّم الطفل على ما قاله كل يوم.',
         intro='الأذكار مكتوبة بمصدرها، وأمام كل ذكر خانة لكل يوم من أيام الأسبوع يعلّم فيها الطفل إذا قاله.'),
    dict(slug='juz-amma-tracker', kind='juz', emoji='🌙', title='جدول متابعة حفظ جزء عمّ',
         seo_title='جدول متابعة حفظ جزء عم للأطفال للطباعة: حفظت، راجعت، سمّعت',
         description='جدول لمتابعة حفظ سور جزء عمّ الـ37 للأطفال: خانات «حفظت» و«راجعت» و«سمّعت» وتاريخ لكل سورة. للطباعة مجانًا.',
         intro='السور مرتبة من الناس إلى النبأ كما يحفظها الأطفال عادة، وأمام كل سورة عدد آياتها وخانات للمتابعة.'),
    dict(slug='juz-tabarak-tracker', kind='juz', emoji='🌿', title='جدول متابعة حفظ جزء تبارك',
         seo_title='جدول متابعة حفظ جزء تبارك للطباعة: حفظت، راجعت، سمّعت',
         description='جدول لمتابعة حفظ سور جزء تبارك الـ11 من المرسلات إلى الملك: خانات «حفظت» و«راجعت» و«سمّعت» وتاريخ لكل سورة. للطباعة مجانًا.',
         intro='السور مرتبة من المرسلات إلى الملك بنفس ترتيب كورس حفظ جزء تبارك، وأمام كل سورة عدد آياتها وخانات للمتابعة.',
         juz=list(range(77, 66, -1)), juz_name='جزء تبارك', juz_url='/courses/juz-tabarak/'),
    dict(slug='juz-qad-sami-tracker', kind='juz', emoji='🌸', title='جدول متابعة حفظ جزء قد سمع',
         seo_title='جدول متابعة حفظ جزء قد سمع للطباعة: حفظت، راجعت، سمّعت',
         description='جدول لمتابعة حفظ سور جزء قد سمع الـ9 من التحريم إلى المجادلة: خانات «حفظت» و«راجعت» و«سمّعت» وتاريخ لكل سورة.',
         intro='السور مرتبة من التحريم إلى المجادلة بنفس ترتيب كورس حفظ جزء قد سمع، وأمام كل سورة عدد آياتها وخانات للمتابعة.',
         juz=list(range(66, 57, -1)), juz_name='جزء قد سمع', juz_url='/courses/juz-qad-sami/'),
    dict(slug='arabic-letters-harakat', kind='harakat', emoji='🔡', title='الحروف بالحركات: فتحة وكسرة وضمة',
         seo_title='ورقة عمل الحروف بالحركات للأطفال للطباعة: فتحة وكسرة وضمة وسكون',
         description='ورقة تدريب للأطفال على قراءة الحروف الهجائية الـ28 بالفتحة والكسرة والضمة والسكون، مع نطق كل حرف. جاهزة للطباعة مجانًا.',
         intro='كل حرف مكتوب بالفتحة والكسرة والضمة والسكون. يقرأ الطفل الصف كله بصوت عالٍ، ويلوّن النجمة لما يقرأه صح.'),
    dict(slug='ramadan-quran-tracker', kind='ramadan', emoji='📖', title='جدول ورد القرآن في رمضان',
         seo_title='جدول ختمة رمضان للطباعة: ورد القرآن اليومي جزء كل يوم',
         description='جدول ختم القرآن في رمضان للطباعة: 30 يومًا، جزء كل يوم، مع خانات للصلاة والصدقة والذكر. مناسب للكبار والأطفال.',
         intro='جزء كل يوم يعني ختمة كاملة في رمضان. لوّن خانة كل يوم تقرأ فيه وردك، وأضف خانات الصلاة والصدقة والذكر.'),
]

# سور أوراق العمل: الفاتحة وجزء عمّ
# الفاتحة + جزء قد سمع وتبارك وعمّ (السور اللي في كورسات الحفظ)
SURAH_SHEETS = [1] + list(range(58, 115))
JUZ_AMMA_ORDER = list(range(114, 77, -1))


def _slug(n):
    from core.en_content import SURAH_EN
    return 'surat-' + re.sub(r'[^a-z]+', '-', re.sub(r"['’`]", '', SURAH_EN[n - 1][0].lower())).strip('-')


def surah_slug_map():
    return {_slug(n): n for n in SURAH_SHEETS}


def _letters_only(w):
    from courses.tajweed import norm
    return norm(w)


@lru_cache(maxsize=None)
def surah_sheet(n):
    """ورقة عمل سورة: النص، والكلمات الناقصة ببنك كلمات، وأسئلة، والإجابات"""
    idx = quran.index()
    info = idx[n - 1]
    verses = quran.verses(n)
    rnd = random.Random(f'ws-{n}')
    # أكمل الناقص: حتى 8 آيات موزعة على السورة، ومن كل آية أطول كلمة (مش أول كلمة) ومتكررتش قبل كده
    picks = [verses[round(i * (len(verses) - 1) / 7)] for i in range(8)] if len(verses) > 8 else list(verses)
    seen_a, blanks, used = set(), [], set()
    for a, text in picks:
        if a in seen_a:
            continue
        seen_a.add(a)
        toks = text.split()
        cands = [(len(_letters_only(t)), -i, i) for i, t in enumerate(toks) if i > 0 or len(toks) == 1]
        cands = [c for c in sorted(cands, reverse=True) if _letters_only(toks[c[2]]) not in used and c[0] >= 3]
        if not cands:
            continue
        i = cands[0][2]
        used.add(_letters_only(toks[i]))
        blanks.append({'a': a, 'before': ' '.join(toks[:i]), 'after': ' '.join(toks[i + 1:]), 'word': WAQF.sub('', toks[i])})
    bank = [b['word'] for b in blanks]
    rnd.shuffle(bank)
    prev_name = idx[n - 2]['name'] if n > 1 else None
    next_name = idx[n]['name'] if n < 114 else None
    facts = [
        ('كم عدد آيات السورة؟', f'{info["count"]} آيات' if 3 <= info['count'] <= 10 else f'{info["count"]} آية'),
        ('هل السورة مكية أم مدنية؟', 'مكية' if info['type'] == 'meccan' else 'مدنية'),
    ]
    if prev_name:
        facts.append(('ما اسم السورة التي قبلها في المصحف؟', f'سورة {prev_name}'))
    if next_name:
        facts.append(('ما اسم السورة التي بعدها في المصحف؟', f'سورة {next_name}'))
    facts.append(('ما أول كلمة في السورة؟' if n == 1 else 'ما أول كلمة في السورة بعد البسملة؟', WAQF.sub('', verses[0][1].split()[0])))
    # أسئلة مسابقة السور (اختيار من متعدد) لو السورة ليها مقال للأطفال
    quiz = []
    from .kids_surah_quiz import SURAHS
    for slug, title, emoji, qs in SURAHS:
        if title.replace('سورة ', '').strip() == info['name']:
            quiz = [{'q': q, 'options': sorted(opts, key=lambda o: rnd.random()), 'right': opts[0], 'why': why}
                    for q, opts, why in qs]
            break
    from core.en_content import SURAH_EN
    return {'n': n, 'name': info['name'], 'count': info['count'], 'type': info['type'], 'verses': verses,
            'blanks': blanks, 'bank': bank, 'facts': facts, 'quiz': quiz, 'slug': _slug(n), 'tr': SURAH_EN[n - 1][0],
            'url': f'/kids/worksheets/{_slug(n)}/', 'kids_article': f'/blog/surat-{slug}-for-kids/' if quiz else '',
            'prev_name': prev_name, 'next_name': next_name,
            # الناس بتدوّر «سورة X للاطفال مكتوبة» أكتر من «ورقة عمل سورة X»، فالعنوان بيبدأ بصيغة البحث
            'seo_title': f'سورة {info["name"]} للأطفال مكتوبة: ورقة عمل للطباعة مع الإجابات',
            'description': f'سورة {info["name"]} للأطفال مكتوبة بالتشكيل في ورقة عمل للطباعة أو PDF: نص السورة، وأكمل الكلمة الناقصة، وأسئلة عن السورة مع ورقة الإجابات. مجانًا.'}


def surah_faq(sheet):
    """أسئلة شائعة لورقة سورة، من بيانات المصحف بس (عدد الآيات، مكية/مدنية، الترتيب، اللي قبلها وبعدها):
    [(سؤال، إجابة نص)] — نفسها بتتعرض في الصفحة وفي FAQPage"""
    name, c, n = sheet['name'], sheet['count'], sheet['n']
    cnt = f'{c} آيات' if 3 <= c <= 10 else f'{c} آية'
    kind = 'مكية' if sheet['type'] == 'meccan' else 'مدنية'
    prev, nxt = sheet.get('prev_name'), sheet.get('next_name')
    if not prev:
        around = f'سورة {name} أول سورة في المصحف، والسورة التي بعدها سورة {nxt}.'
    elif not nxt:
        around = f'سورة {name} آخر سورة في المصحف، والسورة التي قبلها سورة {prev}.'
    else:
        around = f'قبلها في المصحف سورة {prev}، وبعدها سورة {nxt}.'
    return [
        (f'كم عدد آيات سورة {name}؟', f'سورة {name} {cnt}، وهي سورة {kind}، وترتيبها {n} في المصحف.'),
        (f'ما السورة التي قبل سورة {name} والتي بعدها؟', around),
        (f'كيف أطبع سورة {name} للأطفال مكتوبة PDF؟',
         'اضغط زر «اطبع / احفظ PDF» أعلى الورقة، ثم اختر الطابعة أو «حفظ بصيغة PDF». في الورقة نص السورة كاملًا '
         'بالتشكيل، ثم تمرين أكمل الكلمة الناقصة والأسئلة، وفي آخرها ورقة الإجابات لولي الأمر أو المعلم، '
         'ويمكنك إلغاء طباعة الإجابات من الخانة التي بجوار الزر.'),
    ]


def _forms(ch):
    """أشكال الحرف: منفصل، أول، وسط، آخر (بالـ ZWJ عشان المتصفح يرسم الشكل المتصل)"""
    joins_next = ch not in NON_JOINING
    return {'alone': ch, 'start': ch + ZWJ if joins_next else ch, 'middle': ZWJ + ch + ZWJ if joins_next else ZWJ + ch,
            'end': ZWJ + ch}


def general(slug):
    g = next((x for x in GENERAL if x['slug'] == slug), None)
    if not g:
        return None
    g = dict(g, url=f'/kids/worksheets/{slug}/')
    if g['kind'] in ('letters', 'forms'):
        g['letters'] = [dict(_forms(ch), ch=ch, name=nm) for ch, nm in zip(LETTERS, LETTER_NAMES)]
    elif g['kind'] == 'prayer':
        g['rows'], g['days'] = PRAYERS + ['السنن الرواتب', 'صلاة في المسجد / جماعة'], DAYS
    elif g['kind'] == 'adhkar':
        from . import kids_activities as ka
        g['adhkar'] = [d for _, items in ka.adhkar() for d in items]
        g['days'] = DAYS
    elif g['kind'] == 'juz':
        idx = quran.index()
        order = g.get('juz') or JUZ_AMMA_ORDER
        g.setdefault('juz_name', 'جزء عمّ')
        g.setdefault('juz_url', '/courses/juz-amma/')
        g['surahs'] = [(n, idx[n - 1]['name'], idx[n - 1]['count']) for n in order]
    elif g['kind'] == 'harakat':
        rows = []
        for ch, nm in zip(LETTERS, LETTER_NAMES):
            if ch == 'ا':  # الألف ما بتتحركش: الحركات على الهمزة
                rows.append(dict(ch='أ', name='همزة', fatha='أَ', kasra='إِ', damma='أُ', sukun=''))
            else:
                rows.append(dict(ch=ch, name=nm, fatha=ch + '\u064e', kasra=ch + '\u0650', damma=ch + '\u064f', sukun='أَ' + ch + '\u0652'))
        g['letters'] = rows
    elif g['kind'] == 'ramadan':
        g['days30'] = list(range(1, 31))
    return g


def all_sheets():
    idx = quran.index()
    return ([dict(g, url=f'/kids/worksheets/{g["slug"]}/') for g in GENERAL],
            [{'n': n, 'name': idx[n - 1]['name'], 'count': idx[n - 1]['count'], 'url': f'/kids/worksheets/{_slug(n)}/'}
             for n in SURAH_SHEETS])


def urls():
    gen, sur = all_sheets()
    return [g['url'] for g in gen] + [s['url'] for s in sur]
