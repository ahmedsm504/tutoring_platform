"""روابط داخلية بين كل حاجة تخص سورة معينة (أو موضوع معين)، عشان كل صفحة توصّل للباقي:
صفحة السورة في المصحف ⇄ طريقة حفظها (أو يومها في كورس الحفظ) ⇄ ورقة العمل ⇄ شرحها للأطفال ⇄ أسئلتها ⇄ ألعابها.

بيستخدمها: صفحة السورة، صفحة «طريقة حفظ سورة»، ورقة العمل، أيام كورسات الحفظ، وصندوق آخر مقالات «سورة X للأطفال»."""
from functools import lru_cache


@lru_cache(maxsize=None)
def _static_maps():
    from . import kids_activities as ka, kids_games2 as g2, worksheets as ws
    from .kids_surah_quiz import SURAHS
    from . import quran
    names = {s['name']: s['id'] for s in quran.index()}
    quiz = {}
    for slug, title, emoji, qs in SURAHS:
        n = names.get(title.replace('سورة ', '').strip())
        if n:
            quiz[n] = f'/kids/surahs/#story-s-{slug}'
    return {'quiz': quiz, 'sheets': set(ws.SURAH_SHEETS), 'order': set(ka.ORDER_SURAHS),
            'complete': set(g2.COMPLETE_SURAHS), 'match': {name: i for i, (name, _) in enumerate(g2.MATCH_SETS)}}


def surah_links(n, exclude=()):
    """[(رابط، عنوان، إيموجي)] لكل اللي عندنا عن السورة رقم n. exclude = أنواع مش عايزينها (الصفحة الحالية)"""
    from . import quran
    from .surah_hifz import course_day
    from .surah_hifz_intro import INTRO
    from . import worksheets as ws
    m = _static_maps()
    name = quran.index()[n - 1]['name']
    out = []
    if 'mushaf' not in exclude:
        out.append(('mushaf', f'/quran/{n}/', f'سورة {name} مكتوبة مع الاستماع آية آية', '📖'))
    if 'hifz' not in exclude:
        if n in INTRO:
            out.append(('hifz', f'/quran/{n}/hifz/', f'طريقة حفظ سورة {name}: خطة بالأيام والمتشابهات', '📅'))
        else:
            day = course_day(n)
            if day:
                out.append(('hifz', day, f'احفظ سورة {name} في كورس الحفظ المجاني', '🎓'))
    if 'sheet' not in exclude and n in m['sheets']:
        out.append(('sheet', f'/kids/worksheets/{ws._slug(n)}/', f'سورة {name} للأطفال مكتوبة: ورقة عمل للطباعة', '🖨️'))
    if 'kids' not in exclude:
        art = quran.kids_articles().get(n)
        if art:
            out.append(('kids', art[0], f'شرح سورة {name} للأطفال', '🧒'))
    if 'quiz' not in exclude and n in m['quiz']:
        out.append(('quiz', m['quiz'][n], f'أسئلة عن سورة {name} للأطفال بالنجوم', '🌟'))
    if 'games' not in exclude:
        if n in m['complete']:
            out.append(('games', '/kids/games/#complete', f'لعبة أكمل الآية: سورة {name}', '✍️'))
        elif n in m['order']:
            out.append(('games', '/kids/games/#order', f'لعبة رتّب آيات سورة {name}', '🧩'))
        if name in m['match']:
            out.append(('games', '/kids/games/#match', f'صِل كلمات سورة {name} بمعانيها', '🔗'))
    return [(u, t, e) for _, u, t, e in out]


# موضوع بنك الأسئلة ⇄ الكورس/الصفحة اللي بتشرحه
TOPIC_LINKS = {
    'aqeedah': [('/courses/arkan-for-kids/', 'كورس أركان الإسلام والإيمان للأطفال بشهادة', '🎓')],
    'prophets': [('/kids/#anbiya', 'قصص الأنبياء للأطفال بالنجوم', '📜'), ('/kids/games/#guess', 'لعبة خمّن النبي', '🔍')],
    'seerah': [('/courses/seerah-for-kids/', 'كورس السيرة النبوية للأطفال بشهادة', '🎓')],
    'worship': [('/courses/salah-for-kids/', 'كورس تعليم الصلاة للأطفال بشهادة', '🎓'),
                ('/kids/worksheets/prayer-chart/', 'جدول الصلاة الأسبوعي للطباعة', '🖨️')],
    'quran': [('/courses/juz-amma/', 'كورس حفظ جزء عمّ في 30 يوم', '🎓'), ('/kids/surahs/', 'مسابقة سور القرآن للأطفال', '🌟')],
    'sahaba': [('/courses/seerah-for-kids/', 'كورس السيرة النبوية للأطفال بشهادة', '🎓')],
    'manners': [('/kids/adab/', 'آداب الطفل المسلم بالنجوم', '🌷'), ('/kids/adhkar/', 'أذكار الطفل اليومية', '🤲')],
    'quran-stories': [('/kids/#qasas', 'حكايات القرآن للأطفال بالنجوم', '📚'), ('/kids/games/#memory', 'بطاقات الذاكرة: حقائق عن القرآن', '🃏')],
    'duas': [('/kids/adhkar/', 'أذكار الطفل اليومية مع جدول', '🤲'), ('/kids/worksheets/adhkar-chart/', 'جدول الأذكار الأسبوعي للطباعة', '🖨️')],
    'taharah': [('/courses/salah-for-kids/', 'كورس تعليم الصلاة للأطفال: الوضوء خطوة بخطوة', '🎓'),
                ('/kids/questions/worship/', 'أسئلة عن الصلاة والعبادات', '❓')],
    'akhira': [('/courses/arkan-for-kids/', 'كورس أركان الإسلام والإيمان للأطفال', '🎓'), ('/kids/questions/aqeedah/', 'أسئلة عن العقيدة وأركان الإيمان', '❓')],
    'ramadan': [('/ramadan/', 'رمضان مع القرآن: خطة الختمة والورد', '🌙'),
                ('/kids/worksheets/ramadan-quran-tracker/', 'جدول ورد القرآن في رمضان للطباعة', '🖨️')],
    'hajj-eid': [('/courses/arkan-for-kids/', 'كورس أركان الإسلام للأطفال: درس الحج', '🎓')],
    'hijra-ashura': [('/courses/seerah-for-kids/', 'كورس السيرة النبوية للأطفال: الهجرة', '🎓')],
}

# الكورس ⇄ موضوع بنك الأسئلة وأوراق العمل
COURSE_LINKS = {
    'salah-for-kids': [('/kids/questions/worship/', 'أسئلة عن الصلاة والعبادات للأطفال', '❓'),
                       ('/kids/questions/taharah/', 'أسئلة عن الطهارة والوضوء للأطفال', '💧'),
                       ('/kids/worksheets/prayer-chart/', 'جدول الصلاة الأسبوعي للطباعة', '🖨️')],
    'seerah-for-kids': [('/kids/questions/seerah/', 'أسئلة عن السيرة النبوية للأطفال', '❓'),
                        ('/kids/questions/sahaba/', 'أسئلة عن الصحابة للأطفال', '❓'),
                        ('/kids/questions/hijra-ashura/', 'أسئلة عن الهجرة النبوية للأطفال', '❓')],
    'arkan-for-kids': [('/kids/questions/aqeedah/', 'أسئلة عن العقيدة وأركان الإيمان للأطفال', '❓'),
                       ('/kids/questions/akhira/', 'أسئلة عن اليوم الآخر والجنة للأطفال', '🌴'),
                       ('/kids/questions/worship/', 'أسئلة عن أركان الإسلام والعبادات', '❓')],
    'juz-amma': [('/kids/worksheets/#surahs', 'أوراق عمل لكل سورة من جزء عمّ', '🖨️'),
                 ('/kids/worksheets/juz-amma-tracker/', 'جدول متابعة حفظ جزء عمّ للطباعة', '🖨️'),
                 ('/kids/games/#complete', 'لعبة أكمل الآية', '✍️')],
    'juz-tabarak': [('/quran/hifz-surahs/', 'طريقة حفظ كل سورة في القرآن', '📅'),
                    ('/quran/halaqa-schedule/', 'جدول حلقة لجزء تبارك (للمعلم)', '🗓️')],
    'juz-qad-sami': [('/quran/hifz-surahs/', 'طريقة حفظ كل سورة في القرآن', '📅'),
                     ('/quran/halaqa-schedule/', 'جدول حلقة لجزء قد سمع (للمعلم)', '🗓️')],
    'noor-al-bayan': [('/kids/worksheets/arabic-letters-tracing/', 'ورقة تتبّع الحروف الهجائية للطباعة', '✏️'),
                      ('/kids/worksheets/arabic-letter-forms/', 'أشكال الحرف في أول الكلمة ووسطها وآخرها', '🔤')],
}
