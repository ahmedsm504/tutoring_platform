"""الأدوات والمسابقات المجانية في مكان واحد، عشان تتعرض في كل الموقع بنفس الكلام:
قائمة «أدوات مجانية» في الهيدر، قسم الأدوات في الرئيسية، صفحة /free-tools/، شريط «جديد» أعلى الصفحات،
وصندوق الأدوات في صفحات الأسئلة.

كل أداة: key، url (اسم الـ url)، emoji، title، desc، group، badge (اختياري)، promo (جملة شريط «جديد»، للأدوات الجديدة بس)."""
from datetime import date
from functools import lru_cache

from django.urls import reverse

GROUPS = {
    'ar': [('learn', 'تعلّم التجويد والقراءة'), ('hifz', 'الحفظ والمراجعة'), ('kids', 'للأطفال'), ('teach', 'للمعلم والحلقة'),
           ('ramadan', 'رمضان والختمة')],
    'en': [('learn', 'Learn to recite'), ('hifz', 'Memorize and revise'), ('kids', 'For kids'), ('ramadan', 'Ramadan and khatam')],
}

TOOLS = {
    'ar': [
        dict(key='course', url='tajweed_course', emoji='🎓', title='كورس التجويد المجاني بشهادة', group='learn', badge='جديد',
             desc='30 درس قصير في أحكام التجويد بأمثلة صوتية وأسئلة، وفي الآخر اختبار وشهادة باسمك.',
             promo='🎓 جديد: كورس تجويد مجاني في 30 يوم وشهادة باسمك. ابدأ الدرس الأول'),
        dict(key='surah_hifz', url='surah_hifz_index', emoji='📅', title='طريقة حفظ كل سورة', group='hifz', badge='جديد',
             desc='خطة حفظ لكل سورة مقسمة بالآيات على أيام، ومتشابهاتها مع سور تانية، وتسميع كل مقطع بصوتك.'),
        dict(key='tajweed_surah', url='tajweed_index', emoji='🔍', title='استخراج أحكام التجويد من أي سورة', group='learn', badge='جديد',
             desc='اختار السورة تلاقي كل أحكام التجويد اللي فيها: النون والميم الساكنة والمدود والقلقلة، بأمثلتها ورقم الآية.'),
        dict(key='tajweed_charts', url='tajweed_charts', emoji='🖨️', title='جداول التجويد للطباعة PDF', group='learn', badge='جديد',
             desc='3 جداول جاهزة للطباعة والمشاركة: المدود وعدد حركاتها، والنون الساكنة والتنوين، والميم الساكنة والقلقلة.'),
        dict(key='courses', url='courses_index', emoji='📚', title='كورسات مجانية بشهادة', group='learn', badge='جديد',
             desc='نور البيان من الصفر، ومخارج الحروف، وحفظ جزء عم في 30 يوم، والوقف والابتداء: دروس قصيرة بالصوت وشهادة.',
             promo='📚 جديد: 4 كورسات مجانية بشهادة: نور البيان، مخارج الحروف، حفظ جزء عم، الوقف والابتداء'),
        dict(key='tasmee', url='quran_tasmee', emoji='🎙️', title='سمّع حفظك بصوتك', group='hifz', badge='جديد',
             desc='اقرا من حفظك والآيات المخفية بتظهر كلمة كلمة، والكلمة اللي تنساها بتتعلّم عشان تراجعها.',
             promo='🎙️ جديد: سمّع حفظك للقرآن بصوتك والموقع يقولك فين غلطت. جرّبها مجانًا'),
        dict(key='kids', url='kids_corner', emoji='⭐', title='ركن الأطفال', group='kids', badge='جديد',
             desc='30 حكاية من القرآن، ومسابقة 71 سورة، وأذكار وآداب وألعاب، وكل إجابة بنجمة، وفي الآخر شهادة باسم طفلك.',
             promo='⭐ جديد في ركن الأطفال: مسابقة 71 سورة، وأذكار يومية، وألعاب قرآنية بالنجوم'),
        dict(key='nawawi', url='kids_nawawi', emoji='📜', title='الأربعون النووية للأطفال', group='kids', badge='جديد',
             desc='42 حديثًا بنصها وتخريجها، ومع كل حديث شرح مبسط ودرسين وسؤال، وتعلّم على اللي طفلك حفظه.'),
        dict(key='qbank', url='kids_questions', emoji='❓', title='أسئلة دينية للأطفال مع الإجابات', group='kids', badge='جديد',
             desc='أكثر من 200 سؤال في العقيدة والأنبياء والسيرة والعبادات والقرآن، بالدليل والنجوم، ومسابقات رمضان والحج والهجرة.',
             promo='❓ جديد: أكثر من 200 سؤال ديني للأطفال مع الإجابات، ومولّد مسابقات جاهزة للطباعة'),
        dict(key='qbank_print', url='kids_questions_print', emoji='📝', title='مسابقة دينية للأطفال للطباعة', group='teach', badge='جديد',
             desc='اختر المواضيع والسن وعدد الأسئلة، وتطلع ورقة مسابقة مرتبة ومعها ورقة الإجابات. لكل حلقة ومدرسة وبيت.'),
        dict(key='kids_games', url='kids_games', emoji='🎮', title='ألعاب قرآنية للأطفال', group='kids', badge='جديد',
             desc='رتّب آيات السور القصيرة، وخمّن النبي من التلميحات. كل لعبة بنجوم تُجمع للشهادة.'),
        dict(key='kids_adhkar', url='kids_adhkar', emoji='🤲', title='أذكار الطفل اليومية', group='kids', badge='جديد',
             desc='أذكار الصباح والطعام والخروج والنوم بمصادرها، وجدول يعلّم عليه طفلك كل يوم.'),
        dict(key='quiz', url='weekly_quiz', emoji='🎁', title='مسابقة الجمعة العائلية', group='kids', badge='جديد',
             desc='كل جمعة 7 أسئلة جديدة من القرآن والتجويد والحكايات، والعيلة كلها تلعب ولوحة نتايج.',
             promo='🎁 جديد: مسابقة الجمعة العائلية. 7 أسئلة جديدة كل جمعة للعيلة كلها'),
        dict(key='contest', url='ramadan_competition', emoji='🏆', title='مسابقة رمضان القرآنية', group='ramadan', badge='سجّل الآن',
             desc='ورد يومي و3 أسئلة من جزء اليوم ونقاط ولوحة شرف وشهادات، للكبار والأطفال طول رمضان.',
             until=date(2027, 3, 11)),  # بعد المسابقة بتختفي من القوايم (غيّر التاريخ مع مسابقة رمضان الجاي)
        dict(key='quran', url='quran_index', emoji='📖', title='المصحف مكتوب واستماع', group='learn',
             desc='114 سورة بالرسم العثماني، واستماع آية بآية بصوت الحصري والمنشاوي وكبار القراء مع التكرار.'),
        dict(key='adhkar', url='adhkar_index', emoji='📿', title='أذكار الصباح والمساء بالعداد', group='learn', badge='جديد',
             desc='أذكار الصباح والمساء والنوم وبعد الصلاة من القرآن والسنة الصحيحة، بعدّاد لكل ذكر ومصدره، وسبحة إلكترونية.'),
        dict(key='review', url='quran_review', emoji='🔁', title='راجع إيه النهارده؟ ورد المراجعة', group='hifz', badge='جديد',
             desc='قولنا حافظ إيه وقد إيه وقتك، يطلعلك ورد مراجعة كل يوم بالتكرار المتباعد: اللي بتنساه يرجعلك أسرع.'),
        dict(key='asma', url='asma_allah', emoji='✨', title='أسماء الله الحسنى ومعانيها', group='learn', badge='جديد',
             desc='99 اسمًا بشرح مبسط ودليل كل اسم من القرآن أو السنة الصحيحة، ولعبة «إيه معنى الاسم؟» للكبار والأطفال.'),
        dict(key='quran_search', url='quran_search', emoji='🔎', title='ابحث عن آية بكلمة وتفسيرها', group='learn', badge='جديد',
             desc='اكتب كلمة تفتكرها من الآية، يطلعلك اسم السورة ورقم الآية، وصفحة لكل آية فيها التفسير الميسر والاستماع.'),
        dict(key='hifz_plan', url='hifz_planner', emoji='🗓️', title='خطة حفظ القرآن', group='hifz',
             desc='كم صفحة تحفظ في اليوم عشان تختم حفظك في سنة أو 3 أو 5 سنين، بجدول شهري بالسور.'),
        dict(key='tracker', url='quran_tracker', emoji='✅', title='متابعة الحفظ والمراجعة', group='hifz',
             desc='علّم السور اللي حفظتها وتاريخ آخر مراجعة لكل سورة، وشوف اللي محتاج مراجعة.'),
        dict(key='level', url='level_test', emoji='🧭', title='اختبار تحديد المستوى', group='learn',
             desc='أسئلة قصيرة تعرف منها مستواك في القراءة والحفظ والبرنامج المناسب ليك.'),
        dict(key='juz_amma', url='juz_amma_challenge', emoji='🌙', title='تحدي جزء عمّ في 30 يوم', group='kids',
             desc='خطة يومية سهلة للأطفال لحفظ جزء عمّ في شهر، مع متابعة وتسميع.'),
        dict(key='kids_surahs', url='quran_kids', emoji='🧒', title='شرح سور القرآن للأطفال', group='kids',
             desc='شرح مبسط لكل سورة بكلام يفهمه الطفل، مع معاني الكلمات والدروس.'),
        dict(key='certificate', url='quran_certificate', emoji='🏅', title='شهادة حفظ باسم طفلك', group='kids',
             desc='اطبع لطفلك شهادة باسمه لما يحفظ سورة أو جزء، تشجيعًا له.'),
        dict(key='halaqa', url='halaqa_schedule', emoji='🗓️', title='جدول الحلقة للمعلم', group='teach', badge='جديد',
             desc='اختر المقرر ومقدار الحفظ وأيام الحلقة، ويطلع جدول حصص بالتاريخ فيه الحفظ الجديد والمراجعة وخانات للطلاب.',
             promo='🗓️ جديد للمعلمين: جدول حلقة تحفيظ جاهز للطباعة بالتاريخ والمراجعة'),
        dict(key='worksheets', url='kids_worksheets', emoji='🖨️', title='أوراق عمل للأطفال للطباعة', group='teach', badge='جديد',
             desc='ورقة عمل لكل سورة من جزء عمّ وتبارك وقد سمع بالإجابات، وتتبّع الحروف، وجداول الصلاة والأذكار والحفظ.'),
        dict(key='cert_batch', url='quran_certificate', emoji='🏅', title='شهادات تقدير لطلاب الحلقة بالأسماء', group='teach',
             badge='جديد', desc='الصق أسماء الطلاب، واختر الإنجاز، واطبع شهادة لكل طالب مرة واحدة.'),
        dict(key='khatma', url='khatma_planner', emoji='📅', title='حاسبة ختم القرآن', group='ramadan',
             desc='جدول ختمة يوم بيوم بالصفحات والسور، لرمضان أو لشهر أو أسبوع أو سنة.'),
        dict(key='ramadan', url='ramadan', emoji='🌙', title='رمضان مع القرآن', group='ramadan',
             desc='خطة ختمة وورد يومي وأفكار للأسرة عشان تعيش رمضان مع القرآن.'),
    ],
    'en': [
        dict(key='course', url='en_tajweed_course', emoji='🎓', title='Free Tajweed course with certificate', group='learn', badge='New',
             desc='30 short lessons on the rules of Tajweed with audio examples and quizzes, then a final test and a certificate.',
             promo='🎓 New: a free 30-day Tajweed course with a certificate in your name. Start lesson 1'),
        dict(key='alphabet', url='en_c_landing', args=('arabic-alphabet',), emoji='🔤', title='Arabic alphabet for Quran: free course',
             group='learn', badge='New',
             desc='Learn to read the Quran from zero: the 28 letters with English sound guides, vowels and mushaf signs, with audio and a certificate.',
             promo='🔤 New: learn to read the Quran from zero with our free Arabic alphabet course'),
dict(key='qbank', url='en_kids_questions', emoji='❓', title='Islamic quiz for kids, with answers', group='kids', badge='New',
             desc='Easy questions about faith, prophets, Seerah, prayer, Quran and manners, each with its proof, plus printable quizzes.',
             promo='❓ New: Islamic quiz questions for kids with answers, and a printable quiz maker'),
                dict(key='tasmee', url='en_quran_tasmee', emoji='🎙️', title='Memorization test by voice', group='hifz', badge='New',
             desc='Recite from memory in Arabic: the hidden verses appear word by word and the words you miss are marked.',
             promo='🎙️ New: test your Quran memorization by voice and see the words you missed. Try it free'),
        dict(key='kids', url='en_kids_corner', emoji='⭐', title='Kids corner: Quran quiz', group='kids', badge='New',
             desc='20 surahs explained for kids, a 3-question quiz after each, stars and a certificate with your child’s name.',
             promo='⭐ New in the kids corner: daily duas, Islamic manners and Quran games, all with stars'),
        dict(key='kids_games', url='en_kids_games', emoji='🎮', title='Quran games for kids', group='kids', badge='New',
             desc='Put the verses of short surahs in order and guess the prophet from Quran clues. Stars for every game.'),
        dict(key='kids_adhkar', url='en_kids_adhkar', emoji='🤲', title='Daily duas for kids', group='kids', badge='New',
             desc='Duas for waking up, eating, leaving home and bedtime with meanings and sources, and a daily tick list.'),
        dict(key='quiz', url='en_weekly_quiz', emoji='🎁', title='Friday family quiz', group='kids', badge='New',
             desc='7 new questions every Friday for the whole family, with answers, explanations and a family scoreboard.',
             promo='🎁 New: the Friday family quiz. 7 new questions every week for the whole family'),
        dict(key='quran', url='en_quran_index', emoji='📖', title='Read and listen to the Quran', group='learn',
             desc='All 114 surahs in Arabic, verse by verse with audio by great reciters and verse repeat for memorizing.'),
        dict(key='hifz_plan', url='en_hifz_planner', emoji='🗓️', title='Quran memorization planner', group='hifz',
             desc='How many pages a day to memorize the Quran in 1, 3 or 5 years, with a monthly schedule by surah.'),
        dict(key='juz_amma', url='en_juz_amma_challenge', emoji='🌙', title='Juz Amma 30-day challenge', group='kids',
             desc='An easy daily plan for children to memorize Juz Amma in a month.'),
        dict(key='kids_surahs', url='en_quran_kids', emoji='🧒', title='Surahs explained for kids', group='kids',
             desc='Simple explanations of the surahs in words children understand.'),
        dict(key='certificate', url='en_quran_certificate', emoji='🏅', title='Memorization certificate for kids', group='kids',
             desc='Print a certificate with your child’s name when they memorize a surah or a juz.'),
        dict(key='khatma', url='en_khatma_planner', emoji='📅', title='Quran khatam planner', group='ramadan',
             desc='A day-by-day reading schedule by pages and surahs, for Ramadan or any goal.'),
        dict(key='ramadan', url='en_ramadan', emoji='🌙', title='Ramadan Quran plan', group='ramadan',
             desc='A khatam plan, a daily portion and family ideas for living Ramadan with the Quran.'),
    ],
}

# الترتيب في قائمة الهيدر وقسم الرئيسية (الأهم والأجدد الأول)
FEATURED = {'ar': ['course', 'courses', 'tasmee', 'kids', 'quiz', 'contest'],
            'en': ['course', 'alphabet', 'tasmee', 'kids', 'quiz', 'quran']}
NAV = {'ar': ['course', 'courses', 'tasmee', 'kids', 'qbank', 'quiz', 'contest', 'quran', 'hifz_plan', 'tracker', 'juz_amma', 'khatma', 'kids_surahs'],
       'en': ['course', 'alphabet', 'tasmee', 'kids', 'qbank', 'quiz', 'quran', 'hifz_plan', 'khatma', 'juz_amma', 'kids_surahs', 'ramadan']}
QNA_ASIDE = ['course', 'tasmee', 'kids', 'qbank', 'quiz']

# الصفحات اللي مفيهاش شريط «جديد»: لوحات التحكم والبوابات وتسجيل الدخول
_NO_PROMO = ('/admin', '/dashboard', '/teacher', '/student', '/supervisor', '/learning/admin', '/login', '/register',
             '/accounts', '/jobs', '/reminders', '/contact', '/en/contact')


@lru_cache(maxsize=4)
def _all(lang):
    return tuple(dict(t, href=reverse(t['url'], args=t.get('args', ()))) for t in TOOLS[lang])


def tools(lang='ar', keys=None, today=None):
    """الأدوات بالروابط، من غير اللي خلص وقتها (المسابقة بعد رمضان)"""
    today = today or date.today()
    items = [t for t in _all(lang) if not t.get('until') or today < t['until']]
    if keys is not None:
        by_key = {t['key']: t for t in items}
        items = [by_key[k] for k in keys if k in by_key]
    return items


def grouped(lang='ar'):
    items = tools(lang)
    return [{'key': g, 'title': title, 'tools': [t for t in items if t['group'] == g]} for g, title in GROUPS[lang]]


def promo_for(path, lang='ar', today=None):
    """شريط «جديد» أعلى الصفحة: أداة جديدة كل يوم بالتناوب، ومش بيظهر في صفحة الأداة نفسها"""
    if path.startswith(_NO_PROMO):
        return None
    candidates = [t for t in tools(lang) if t.get('promo') and not path.startswith(t['href'])]
    if not candidates:
        return None
    today = today or date.today()
    return candidates[today.toordinal() % len(candidates)]
