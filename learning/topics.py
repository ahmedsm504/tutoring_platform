"""«آيات عن …»: صفحة لكل موضوع فيها الآيات اللي ذُكر فيها لفظ الموضوع ومشتقاته، بترتيب المصحف.

الاختيار آلي من نص المصحف الإملائي (learning/ayah._index) بأنماط كلمات متراجعة يدويًا، ومعاها
استثناءات للآيات اللي اللفظ فيها بمعنى تاني (زي «فعدلك» بمعنى سوّاك). الصفحة بتقول صراحة إن دي
الآيات اللي ورد فيها اللفظ، مش كل ما يتعلق بالموضوع.
"""
import re
from functools import lru_cache

from . import ayah, quran

_P = r'(?:و|ف)?(?:ب|ل)?(?:ال|لل)?'

# slug, الاسم بالعربي, الاسم بالإنجليزي, وصف عربي, وصف إنجليزي, النمط, آيات مستثناة
TOPICS = [
    ('patience', 'الصبر', 'Patience (Sabr)',
     'الصبر من أكثر الأخلاق التي أمر الله بها في القرآن، وأثنى على أهله في مواضع كثيرة.',
     'Patience (sabr) is one of the virtues the Quran commands most often and praises in many places.',
     _P + r'(?:صبر|اصبر|صابر|يصبر|تصبر|نصبر|اصطبر|صبار)\S*', ()),
    ('rizq', 'الرزق', 'Provision (Rizq)',
     'الرزق بيد الله وحده، وفي هذه الآيات حديث القرآن عن الرزق ومن يرزق العباد.',
     'Provision (rizq) is in the hands of Allah alone; these verses speak about provision and its Provider.',
     _P + r'(?:رزق|يرزق|ارزق|نرزق|رازق|رزاق|مرزوق)\S*', ()),
    ('gratitude', 'الشكر', 'Gratitude (Shukr)',
     'الشكر اعتراف بنعم الله واستعمالها في طاعته، وقد تكرر الأمر به والثناء على الشاكرين.',
     'Gratitude (shukr) is acknowledging the blessings of Allah and using them in His obedience.',
     _P + r'(?:شكر|يشكر|اشكر|تشكر|نشكر|شاكر|شكور)\S*', ()),
    ('istighfar', 'الاستغفار', 'Seeking Forgiveness (Istighfar)',
     'الاستغفار طلب المغفرة من الله، وفي هذه الآيات الأمر به وذكر المستغفرين.',
     'Istighfar is asking Allah for forgiveness; these verses command it and mention those who do it.',
     _P + r'(?:استغفر|يستغفر|تستغفر|نستغفر|مستغفر|استغفار)\S*', ()),
    ('tawbah', 'التوبة', 'Repentance (Tawbah)',
     'التوبة الرجوع إلى الله بترك الذنب والندم عليه، والله يقبل التوبة عن عباده.',
     'Repentance (tawbah) is turning back to Allah by leaving sin and regretting it.',
     _P + r'(?:توب|تاب|تابا|تابوا|يتوب|اتوب|نتوب|تواب|متاب)(?:وا|ت|ه|هم|كم|نا|ون|ين|ا|ي|يه)?', ()),
    ('tawakkul', 'التوكل على الله', 'Trust in Allah (Tawakkul)',
     'التوكل اعتماد القلب على الله مع الأخذ بالأسباب، وهذه الآيات التي ذُكر فيها.',
     'Tawakkul is relying on Allah with the heart while taking the means.',
     _P + r'(?:توكل|يتوكل|نتوكل|متوكل)\S*', ()),
    ('parents', 'بر الوالدين', 'Honouring Parents',
     'أوصى الله بالوالدين إحسانًا وقرن ذلك بعبادته في أكثر من موضع.',
     'Allah commands kindness to parents and joins it with His worship in more than one place.',
     r'(?:و|ف)?(?:ب|ل)?(?:والدي|الوالدين|للوالدين|والدته|والداه|والدتي|والدتك|بوالدتي)\S*', ()),
    ('orphans', 'اليتيم', 'Orphans',
     'حفظ القرآن حقوق اليتيم وأمر بالإحسان إليه ونهى عن أكل ماله.',
     'The Quran protects the rights of orphans, commands kindness to them and forbids consuming their wealth.',
     _P + r'(?:يتيم|يتامي|ايتام)\S*', ()),
    ('prayer', 'الصلاة', 'Prayer (Salah)',
     'الصلاة عمود الدين، وقد أمر الله بإقامتها والمحافظة عليها في آيات كثيرة.',
     'Prayer (salah) is the pillar of the religion; Allah commands establishing and guarding it.',
     _P + r'(?:صلاه|صلاتهم|صلاتك|صلاتي|صلاته|صلوات|صلواتهم)', ()),
    ('zakah', 'الزكاة', 'Zakah',
     'الزكاة ركن من أركان الإسلام، وكثيرًا ما قرنها الله بالصلاة في كتابه.',
     'Zakah is a pillar of Islam, often mentioned together with prayer in the Quran.',
     _P + r'(?:زكاه)', ()),
    ('fasting', 'الصيام', 'Fasting (Siyam)',
     'فرض الله الصيام على المؤمنين، وهذه الآيات التي ذُكر فيها الصيام وأحكامه.',
     'Allah prescribed fasting for the believers; these verses mention fasting and its rulings.',
     _P + r'(?:صيام|صوم|تصوموا|صائمين|صائمات|فليصمه)\S*', ()),
    ('hajj', 'الحج', 'Hajj',
     'الحج ركن الإسلام الخامس، فرضه الله على من استطاع إليه سبيلًا.',
     'Hajj is the fifth pillar of Islam, obligatory on whoever is able to undertake it.',
     r'(?:و|ف)?(?:ب|ل)?(?:الحج|حج|حجوا|لحج)', ()),
    ('justice', 'العدل', 'Justice',
     'أمر الله بالعدل والقسط في القول والحكم والشهادة حتى مع من نكره.',
     'Allah commands justice and fairness in speech, judgement and testimony, even with those we dislike.',
     _P + r'(?:عدل|اعدلوا|تعدلوا|قسط|مقسطين|اقسطوا|تقسطوا)\S*', ((2, 48), (2, 123), (5, 95), (6, 1), (6, 70), (6, 150), (27, 60), (82, 7))),
    ('truthfulness', 'الصدق', 'Truthfulness',
     'الصدق من صفات المؤمنين، وقد أمر الله أن نكون مع الصادقين.',
     'Truthfulness is a quality of the believers; Allah commands us to be with the truthful.',
     r'(?:و|ف)?(?:ب|ل)?(?:الصدق|صدق|صدقوا|صادقين|الصادقين|الصادقون|الصادقات|صادقون|لصادقون|صادق)', ()),
    ('mercy', 'الرحمة', 'Mercy',
     'رحمة الله وسعت كل شيء، وهذه الآيات التي ذُكرت فيها الرحمة.',
     "Allah's mercy encompasses everything; these are the verses that mention mercy.",
     _P + r'(?:رحمه|رحمتي|رحمتك|رحمته|رحمتنا|رحمت|رحماء)', ()),
    ('ihsan', 'الإحسان', 'Excellence and Kindness (Ihsan)',
     'الإحسان أعلى مراتب الدين، والله يحب المحسنين.',
     'Ihsan is the highest level of faith, and Allah loves those who do good.',
     _P + r'(?:احسان|محسنين|محسنون|محسن|احسنوا|احسنتم|يحسنون)\S*', ()),
    ('hope', 'عدم اليأس من رحمة الله', "Hope in Allah's Mercy",
     'نهى الله عن القنوط من رحمته واليأس من روحه، مهما كثرت الذنوب أو اشتد الكرب.',
     "Allah forbids despairing of His mercy, however great the sins or the hardship.",
     _P + r'(?:تقنطوا|قانطين|يقنط|يقنطون|قنوط|تياسوا)\S*', ()),
]

BY_SLUG = {t[0]: t for t in TOPICS}


@lru_cache(maxsize=64)
def ayat(slug):
    """[(سورة، آية)] بترتيب المصحف"""
    t = BY_SLUG[slug]
    rx = re.compile(r' ' + t[5] + r'(?= |$)')
    skip = set(t[6])
    return tuple((s, a) for s, a, x in ayah._index() if (s, a) not in skip and rx.search(x))


def topic(slug, lang='ar', with_text=True):
    t = BY_SLUG.get(slug)
    if not t:
        return None
    refs = ayat(slug)
    d = {'slug': slug, 'ar': t[1], 'en': t[2], 'desc_ar': t[3], 'desc_en': t[4], 'count': len(refs)}
    if with_text:
        names = {m['id']: m['name'] for m in quran.index()}
        rows = []
        for s, a in refs:
            row = {'s': s, 'a': a, 'surah': names[s], 'text': dict(quran.verses(s, a, a))[a]}
            if lang == 'ar':
                row['tafsir'] = ayah.tafsir(s, a)
            else:
                row['en'] = ayah.translation(s, a)
            rows.append(row)
        d['rows'] = rows
    return d


@lru_cache(maxsize=1)
def _by_ayah():
    out = {}
    for t in TOPICS:
        for ref in ayat(t[0]):
            out.setdefault(ref, []).append((t[0], t[1], t[2]))
    return out


def topics_for(s, a):
    """[(slug، الاسم بالعربي، الاسم بالإنجليزي)] للمواضيع اللي الآية دي فيها"""
    return _by_ayah().get((s, a), [])


def topics_for_surah(n, limit=4):
    """أكتر المواضيع اللي ليها آيات في السورة: [(slug، الاسم، عدد الآيات)]"""
    out = [(t[0], t[1], sum(1 for s, _ in ayat(t[0]) if s == n)) for t in TOPICS]
    return sorted([x for x in out if x[2]], key=lambda x: -x[2])[:limit]


DAILY_POOL = ('hope', 'mercy', 'patience', 'gratitude', 'tawakkul', 'istighfar', 'parents', 'ihsan')


def verse_of_day(day=None):
    """آية اليوم: آية ثابتة طول اليوم من مواضيع الأمل والرحمة والصبر... (نفس الآية لكل الزوار)"""
    import datetime
    day = day or datetime.date.today()
    pool = sorted({ref for slug in DAILY_POOL for ref in ayat(slug)})
    s, a = pool[day.toordinal() % len(pool)]
    tf = ayah.tafsir(s, a)
    return {'s': s, 'a': a, 'surah': quran.surah_name(s), 'text': dict(quran.verses(s, a, a))[a],
            'tafsir': (tf[:220].rsplit(' ', 1)[0] + '…') if len(tf) > 220 else tf,
            'en': ayah.translation(s, a)}


def all_topics():
    return [topic(t[0], with_text=False) for t in TOPICS]
