"""دعوة الحجز في المقال على حسب موضوعه: مقال عن الأطفال يكلم ولي الأمر عن طفله، ومقال عن التجويد يعرض
تصحيح التلاوة، ومقال عن الحفظ يعرض خطة حفظ... ومعاها رابط للباقة المناسبة في صفحة الباقات.

الزرار بيبعت ?program=<slug>&ref=article-mid|article-end عشان تقرير مصادر الحجوزات يعرف أنهي مقال جاب الحجز.
"""
import re

TOPICS = {
    'kids': {
        'program': 'nourania',
        'ar': ('عايز طفلك يحفظ القرآن وهو بيحبه؟ في الحلقة التجريبية المعلمة بتحدد مستواه وتبدأ معاه بالتشجيع واللعب، من غير ضغط.',
               'احجز حلقة مجانية لطفلك', 'تفاصيل تحفيظ القرآن للأطفال أونلاين'),
        'en': ('Want your child to love learning the Quran? In the free trial class the teacher checks their level and starts with encouragement and games, never pressure.',
               "Book your child's free class", 'See the kids programme'),
    },
    'teens': {
        'program': 'himma',
        'ar': ('ابنك أو بنتك بين 10 و15 سنة؟ باقة الهمة العالية بتمشي معاهم في الحفظ بتدرج ومتابعة أسبوعية تناسب المدرسة.',
               'احجز حلقة تجريبية مجانية', 'تفاصيل تحفيظ القرآن للمراهقين أونلاين'),
        'en': ('Is your child between 10 and 15? Our teen programme builds memorisation step by step with weekly follow-up that fits around school.',
               'Book a free trial class', 'See the teen programme'),
    },
    'tajweed': {
        'program': 'ghiras',
        'ar': ('عايز تتأكد إن تلاوتك صح؟ معلمة متقنة هتسمعك وتصحح مخارجك وأحكامك في حلقة تجريبية مجانية.',
               'احجز حلقة تصحيح مجانية', 'تفاصيل تعليم التجويد أونلاين وتصحيح التلاوة'),
        'en': ('Not sure your recitation is right? A qualified teacher will listen to you and correct your letters and tajweed in a free trial class.',
               'Book a free recitation check', 'See the recitation programme'),
    },
    'reading': {
        'program': 'nour-albayan',
        'ar': ('لسه بتتعلم تقرأ الحروف العربية؟ دورة نور البيان بتأسسك في القراءة الصحيحة خطوة بخطوة.',
               'احجز حلقة تجريبية مجانية', 'تفاصيل دورة نور البيان'),
        'en': ('Still learning to read Arabic letters? Our Noor Al-Bayan course builds correct reading step by step.',
               'Book a free trial class', 'See the reading course'),
    },
    'hifz': {
        'program': 'sufaraa',
        'ar': ('عايز تحفظ القرآن وتثبته؟ المعلمة هتعملك خطة حفظ ومراجعة على قد وقتك وتتابعك فيها كل حصة.',
               'احجز حلقة تجريبية مجانية', 'تفاصيل تحفيظ القرآن للكبار أونلاين'),
        'en': ('Want to memorise the Quran and keep it? Your teacher will build a memorisation and revision plan around your time and follow you every class.',
               'Book a free trial class', 'See the memorisation programme'),
    },
    'general': {
        'program': '',
        'ar': ('عايز تفهم القرآن وتحفظه مع معلمة متقنة أونلاين؟ أول حلقة مجانية، والمواعيد على توقيت بلدك.',
               'احجز حلقة تجريبية مجانية', 'باقات تحفيظ القرآن أونلاين'),
        'en': ('Want to understand and memorise the Quran with a qualified teacher online? Your first class is free, scheduled in your time zone.',
               'Book a free trial class', 'See programmes'),
    },
}

_KW = [
    ('teens', r'مراهق|المراهقين|teen|teenager'),
    ('kids', r'طفل|أطفال|الأطفال|للأطفال|ابني|ابنك|الصغار|kids?\b|child|children|toddler'),
    ('reading', r'نور البيان|القاعدة النورانية|الحروف الهجائية|noor al-?bayan|qaida|arabic letters|learn to read'),
    ('tajweed', r'الوقف والابتداء|علامات الوقف|السكت|waqf|تجويد|مخارج|إدغام|إخفاء|إظهار|إقلاب|قلقلة|المدود|أحكام المد|الغنة|تفخيم|ترقيق|التلاوة|النطق|لحن|tajweed|tajwid|makharij|pronunciation|recitation|recite|sun and moon|qalqal|ghunnah|madd|idgham|ikhfa|izhar|iqlab|noon sakin|meem sakin|الشمسية|القمرية|النون الساكنة|الميم الساكنة'),
    ('hifz', r'حفظ|الحفظ|مراجعة|المراجعة|تثبيت|نسيان|ختم|memori[sz]|hifz|revision|forget'),
]
_CATEGORY = {'kids': 'kids', 'tajweed': 'tajweed', 'hifz': 'hifz'}


def topic_for(post):
    if post.slug == 'quran-first-reading-or-hifz':
        return 'reading'
    if post.slug in ('online-quran-lesson-comparison', 'saudi-online-quran-time-confirmation'):
        return 'general'
    title = (post.title or '') + ' ' + (post.slug or '')
    for key, rx in _KW:
        if re.search(rx, title, re.I):
            return key
    cat = getattr(getattr(post, 'category', None), 'slug', '')
    return _CATEGORY.get(cat, 'general')


RAMADAN_UNTIL = (2027, 3, 12)  # بعد العيد بيومين بنشيل رابط رمضان من المقالات العامة


def tools_for(post, key):
    """روابط أدوات مجانية مناسبة لموضوع المقال (روابط داخلية بتساعد جوجل يكتشف الصفحات دي ويرتبها)"""
    from datetime import date
    title = f'{post.title} {post.slug}'
    ramadan_season = date.today() <= date(*RAMADAN_UNTIL)
    tools = []
    if re.search(r'رمضان|ramadan', title, re.I) or (ramadan_season and key == 'general'):
        tools.append(('/ramadan/', 'خطة رمضان مع القرآن 🌙'))
    # الأذكار والتفسير: روابط للصفحات الجديدة لو المقال عنهم (لغير مقالات الأطفال)
    if key not in ('kids', 'teens'):
        if re.search(r'أذكار الصباح|اذكار الصباح|أذكار المساء|اذكار المساء|morning-adhkar|evening-adhkar', title, re.I):
            tools.append(('/adhkar/morning/', 'أذكار الصباح والمساء بالعدّاد 📿'))
        elif re.search(r'أذكار النوم|اذكار النوم|sleep', title, re.I) and re.search(r'ذكر|أذكار|اذكار|دعاء|adhkar|dua', title, re.I):
            tools.append(('/adhkar/sleep/', 'أذكار النوم بالعدّاد 🌙'))
        elif re.search(r'بعد الصلاة|after-prayer', title, re.I):
            tools.append(('/adhkar/after-prayer/', 'الأذكار بعد الصلاة بالعدّاد 🕌'))
        elif re.search(r'أذكار|اذكار|التسبيح|الاستغفار|سبحة|adhkar|tasbeeh|istighfar', title, re.I):
            tools.append(('/adhkar/', 'الأذكار اليومية بالعدّاد والسبحة 📿'))
        if re.search(r'أسماء الله|اسماء الله|الأسماء الحسنى|asma', title, re.I):
            tools.append(('/asma-allah/', 'أسماء الله الحسنى ومعانيها بالدليل ✨'))
        from learning.topics import TOPICS
        for slug, name, *_ in TOPICS:
            if re.search(r'(?:آيات|ايات)\s+(?:عن|في)\s+' + re.escape(name), title) or f'{name} في القرآن' in title:
                tools.append((f'/quran/topics/{slug}/', f'آيات عن {name} مع التفسير 🗂️'))
                break
        if re.search(r'تفسير|معنى آية|معنى اية|tafsir', title, re.I):
            tools.append(('/quran/search/', 'ابحث عن آية بكلمة واقرأ تفسيرها 🔎'))
    # الكورسات المجانية الجديدة (/courses/) على حسب موضوع المقال بالظبط
    if re.search(r'الوقف|الابتداء|السكت|waqf', title, re.I):
        tools.append(('/courses/waqf-ibtida/', 'كورس الوقف والابتداء المجاني 🎓'))
    elif re.search(r'مخارج|صفات الحروف|makharij', title, re.I):
        tools.append(('/courses/makharij/', 'كورس مخارج الحروف المجاني 🎓'))
    elif re.search(r'نور البيان|النوراني|الحروف الهجائية|noor|qaida|nourania', title, re.I):
        tools.append(('/courses/noor-al-bayan/', 'كورس نور البيان المجاني من الصفر 🎓'))
    elif re.search(r'جزء عم|جزء عمّ|juz-?(30|amma)', title, re.I):
        tools.append(('/courses/juz-amma/', 'كورس حفظ جزء عم في 30 يوم 🎓'))
    if key in ('kids', 'teens'):
        if re.search(r'surat-.*-for-kids', post.slug or ''):
            tools.append(('/kids/surahs/', 'مسابقة سور القرآن للأطفال 🌟'))
        if re.search(r'الهجرة|عاشوراء|hijra|ashura', title, re.I):
            tools.append(('/kids/questions/hijra-ashura/', 'أسئلة عن الهجرة وعاشوراء للأطفال ❓'))
        elif re.search(r'الحج|الأضحى|العيد|hajj|eid', title, re.I):
            tools.append(('/kids/questions/hajj-eid/', 'أسئلة عن الحج والعيد للأطفال ❓'))
        elif re.search(r'رمضان|الصيام|ramadan', title, re.I):
            tools.append(('/kids/questions/ramadan/', 'مسابقة رمضان للأطفال ❓'))
        if re.search(r'الصلاة|الوضوء|salah|prayer', title, re.I):
            tools.append(('/courses/salah-for-kids/', 'كورس تعليم الصلاة للأطفال 🎓'))
        elif re.search(r'السيرة|المولد|seerah|prophet-muhammad', title, re.I):
            tools.append(('/courses/seerah-for-kids/', 'كورس السيرة النبوية للأطفال 🎓'))
        elif re.search(r'أركان|اركان|arkan|pillars', title, re.I):
            tools.append(('/courses/arkan-for-kids/', 'كورس أركان الإسلام للأطفال 🎓'))
        if re.search(r'قصة (سيدنا|النبي)|قصص الأنبياء|نبي الله|prophet-', title, re.I):
            tools.append(('/kids/questions/prophets/', 'أسئلة عن الأنبياء للأطفال مع الإجابات ❓'))
        elif re.search(r'الصحابة|صحابي|sahaba|companions', title, re.I):
            tools.append(('/kids/questions/sahaba/', 'أسئلة عن الصحابة للأطفال ❓'))
        if re.search(r'أسئلة|اسئلة|مسابقة|questions|quiz', title, re.I):
            tools.append(('/kids/questions/', 'أسئلة دينية للأطفال مع الإجابات ❓'))
        if re.search(r'ورقة عمل|أوراق عمل|worksheet|جزء عم|جزء عمّ', title, re.I):
            tools.append(('/kids/worksheets/', 'أوراق عمل للأطفال للطباعة 🖨️'))
        if re.search(r'دعاء|أذكار|اذكار|adhkar|dua', title, re.I):
            tools.append(('/kids/adhkar/', 'أذكار الطفل اليومية 🤲'))
        if re.search(r'النووية|حديث|أحاديث|احاديث|hadith', title, re.I):
            tools.append(('/kids/nawawi/', 'الأربعون النووية للأطفال بشرح مبسط 📜'))
        if re.search(r'آداب|أدب|أخلاق|adab|manners|etiquette', title, re.I):
            tools.append(('/kids/adab/', 'آداب الطفل المسلم بالنجوم 🌷'))
        tools += [('/kids/', 'ركن الأطفال: حكايات ونجوم ⭐'), ('/kids/games/', 'ألعاب قرآنية للأطفال 🎮'),
                  ('/quran/juz-amma-challenge/', 'تحدي جزء عمّ في 30 يوم')]
    elif key == 'hifz':
        if re.search(r'تبارك|الملك|القلم|الحاقة|المعارج|نوح|الجن|المزمل|المدثر|القيامة|الإنسان|المرسلات|tabarak|mulk', title, re.I):
            tools.append(('/courses/juz-tabarak/', 'كورس حفظ جزء تبارك في 30 يوم 🎓'))
        elif re.search(r'المجادلة|الحشر|الممتحنة|الصف|الجمعة|المنافقون|التغابن|الطلاق|التحريم|قد سمع|mujadila', title, re.I):
            tools.append(('/courses/juz-qad-sami/', 'كورس حفظ جزء قد سمع في 30 يوم 🎓'))
        tools += [('/quran/tasmee/', 'سمّع حفظك بصوتك 🎙️'), ('/courses/juz-amma/', 'كورس حفظ جزء عم في 30 يوم 🎓'),
                  ('/quran/hifz-tracker/', 'متابعة الحفظ والمراجعة')]
    elif key in ('tajweed', 'reading'):
        tools += [('/tajweed-course/', 'كورس تجويد مجاني بشهادة 🎓'), ('/courses/', 'كل الكورسات المجانية'),
                  ('/quran/', 'المصحف مع الاستماع لكل آية')]
    else:
        tools += [('/courses/', 'كورسات قرآن مجانية بشهادة 🎓'), ('/quran/khatma/', 'حاسبة ختم القرآن')]
    seen, out = set(), []
    for t in tools:
        if t[0] not in seen:
            seen.add(t[0]); out.append(t)
    tools = out
    return tools[:3]


def tools_for_en(post, key):
    """نفس فكرة tools_for للمقالات الإنجليزي: روابط للأدوات المجانية الإنجليزي"""
    from datetime import date
    title = f'{post.title} {post.slug}'
    tools = []
    if re.search(r'ramadan', title, re.I) or (date.today() <= date(*RAMADAN_UNTIL) and key == 'general'):
        tools.append(('/en/ramadan/', 'Ramadan Quran plan 🌙'))
    if key in ('kids', 'teens'):
        tools += [('/en/kids/', 'Kids corner: Quran quiz with stars ⭐'), ('/en/quran/juz-amma-challenge/', 'Juz Amma 30-day challenge'),
                  ('/en/quran/certificate/', 'A memorization certificate for your child 🏅')]
    elif key == 'hifz':
        if re.search(r'تبارك|الملك|القلم|الحاقة|المعارج|نوح|الجن|المزمل|المدثر|القيامة|الإنسان|المرسلات|tabarak|mulk', title, re.I):
            tools.append(('/courses/juz-tabarak/', 'كورس حفظ جزء تبارك في 30 يوم 🎓'))
        elif re.search(r'المجادلة|الحشر|الممتحنة|الصف|الجمعة|المنافقون|التغابن|الطلاق|التحريم|قد سمع|mujadila', title, re.I):
            tools.append(('/courses/juz-qad-sami/', 'كورس حفظ جزء قد سمع في 30 يوم 🎓'))
        tools += [('/en/quran/memorization-test/', 'Test your memorization by voice 🎙️'), ('/en/quran/memorization-planner/', 'Quran memorization planner')]
    elif key in ('tajweed', 'reading'):
        tools += [('/en/tajweed-course/', 'Free Tajweed course with a certificate 🎓'), ('/en/quran/', 'Read and listen to the Quran verse by verse')]
    else:
        tools.append(('/en/quran/khatam-planner/', 'Quran khatam planner'))
    return tools[:3]


def for_post(post, en=False):
    key = topic_for(post)
    t = TOPICS[key]
    text, button, program_label = t['en' if en else 'ar']
    return {'topic': key, 'program': t['program'], 'text': text, 'button': button, 'program_label': program_label,
            'tools': tools_for_en(post, key) if en else tools_for(post, key),
            'program_url': f"/programs/{t['program']}/" if t['program'] in ('nourania', 'ghiras', 'himma', 'sufaraa') else ''}
