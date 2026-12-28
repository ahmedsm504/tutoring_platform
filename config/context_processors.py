from django.conf import settings
from django.utils.encoding import iri_to_uri


def seo(request):
    """رابط الـ canonical الصح دايمًا على https://alagme.com مهما كان الدومين اللي الزائر جه منه"""
    site_url = getattr(settings, 'CANONICAL_URL', 'https://alagme.com').rstrip('/')
    # الروابط العربية بتتكتب percent-encoded زي ما هي في sitemap.xml بالظبط (نفس الرابط حرفيًا في الاتنين)
    canonical = site_url + iri_to_uri(request.path)
    page = request.GET.get('page', '')
    if page.isdigit() and int(page) > 1:
        canonical += f'?page={int(page)}'
    wa = getattr(settings, 'WHATSAPP_PUBLIC_NUMBER', '')
    # عنوان/وصف جوجل المعدّل للرابط ده (محسّن نسبة النقر أو المراجعة)، للصفحة الأولى بس مش صفحات الترقيم
    from core import serp
    override = None if page.isdigit() and int(page) > 1 else serp.for_path(request.path)
    return {
        'SERP_OVERRIDE': override,
        'SITE_URL': site_url,
        'canonical_url': canonical,
        'SITE_NAME': getattr(settings, 'SITE_NAME', ''),
        'WHATSAPP_PUBLIC_NUMBER': wa,
        'BING_SITE_VERIFICATION': getattr(settings, 'BING_SITE_VERIFICATION', ''),
        'WHATSAPP_LINK': f'https://wa.me/{wa}' if wa else '',
    }


def lang(request):
    """لغة الصفحة: كل اللي تحت /en/ إنجليزي (LTR)، والباقي عربي.
    ALT_URL = رابط نفس الصفحة باللغة التانية (لزرار تبديل اللغة و hreflang). الـ view تقدر تبعت LANG/ALT_URL بنفسها
    (زي المقالات الإنجليزي) وده بيغلب على القيم هنا."""
    from django.urls import NoReverseMatch, reverse
    from core.en_content import PAIRS
    from core.fr_content import FR_ALT, FR_PAIRS
    path = request.path or '/'
    is_en = path == '/en' or path.startswith('/en/')
    is_fr = path == '/fr' or path.startswith('/fr/')
    alt = fr_url = ar_url = en_url = ''
    m = getattr(request, 'resolver_match', None)
    name = m.url_name if m and not m.namespace else None
    if is_fr:
        if name in FR_ALT:
            ar_url, en_url = (reverse(x) for x in FR_ALT[name])
        return {'LANG': 'fr', 'LTR': True, 'ALT_URL': ar_url, 'AR_URL': ar_url, 'EN_URL': en_url, 'FR_URL': path}
    if name in PAIRS:
        try:
            alt = reverse(PAIRS[name])
        except NoReverseMatch:
            alt = ''
    if name in FR_PAIRS:
        fr_url = reverse(FR_PAIRS[name])
    return {'LANG': 'en' if is_en else 'ar', 'LTR': is_en, 'ALT_URL': alt, 'FR_URL': fr_url}


# شريط رمضان: بيظهر لوحده من أول شعبان لحد العيد ويختفي بعدها (مش محتاج حد يشغله أو يقفله).
# لرمضان الجاي: غيّر التواريخ دي بس.
RAMADAN_START = (2027, 2, 8)   # 1 رمضان 1448 تقريبًا
BANNER_FROM = (2027, 1, 9)     # حوالي 1 شعبان
BANNER_UNTIL = (2027, 3, 12)   # بعد العيد بيومين
_NO_BANNER = ('/admin', '/dashboard', '/teacher', '/student', '/supervisor', '/learning/admin', '/ramadan',
              '/en/ramadan', '/login', '/register', '/accounts')


def season(request):
    from datetime import date
    from django.utils import timezone
    today = timezone.localdate()
    path = request.path or '/'
    if not (date(*BANNER_FROM) <= today <= date(*BANNER_UNTIL)) or path.startswith(_NO_BANNER) or path.startswith('/fr'):
        return {}
    en = path == '/en' or path.startswith('/en/')
    days = (date(*RAMADAN_START) - today).days
    if days > 0:
        text = (f'{days} day{"" if days == 1 else "s"} to Ramadan 🌙 Get your Quran plan ready' if en
                else f'باقي {days} {"أيام" if 3 <= days <= 10 else "يوم"} على رمضان 🌙 سجّل في مسابقة رمضان القرآنية للكبار والصغار')
    else:
        text = ('Ramadan Mubarak 🌙 Your daily Quran plan and kids\' challenge' if en
                else 'رمضان كريم 🌙 أسئلة مسابقة رمضان النهارده مستنياك')
    # بالعربي الشريط بيودي على المسابقة (contest)، وصفحة رمضان فيها الخطط
    return {'RAMADAN_BANNER': {'text': text, 'url': '/en/ramadan/' if en else '/ramadan/competition/'}}


def free_tools(request):
    """قائمة «أدوات مجانية» في الهيدر وشريط «جديد» أعلى الصفحات (الأدوات نفسها في core/free_tools.py)"""
    from django.urls import reverse
    from core import free_tools as ft
    path = request.path or '/'
    lang = 'en' if path == '/en' or path.startswith('/en/') or path.startswith('/fr/') else 'ar'
    if path == '/fr' or path.startswith('/fr/'):
        return {'NAV_TOOLS': ft.tools('en', ft.NAV['en']), 'PROMO_BAR': None, 'FEATURED_TOOLS': ft.tools('en', ft.FEATURED['en']),
                'ASIDE_TOOLS': [], 'TOOLS_COUNT': len(ft.tools('en')), 'FREE_TOOLS_URL': reverse('en_free_tools')}
    return {'NAV_TOOLS': ft.tools(lang, ft.NAV[lang]), 'PROMO_BAR': ft.promo_for(path, lang),
            'FEATURED_TOOLS': ft.tools(lang, ft.FEATURED[lang]), 'ASIDE_TOOLS': ft.tools(lang, ft.QNA_ASIDE),
            'TOOLS_COUNT': len(ft.tools(lang)),
            'FREE_TOOLS_URL': reverse('en_free_tools' if lang == 'en' else 'free_tools')}


# Only public content and tools. Booking, confirmations, accounts and private portals stay ad-free.
AUTO_AD_PAGES = frozenset('''
    home pricing program_page country_page countries free_tools tajweed_charts
    tajweed_course tajweed_lesson courses_index c_landing c_lesson ramadan
    quran_surah quran_surah_hifz quran_surah_tafsir quran_topic quran_juz
    hifz_planner hifz_preset khatma_planner khatma_preset juz_amma_challenge
    asma_allah quality_standards about level_test site_index
    privacy terms editorial_policy blog_list blog_detail category_posts word_guides
    question_list ask question_detail topic_hub topic_hub_page video_list video_detail
    quran_index quran_kids kids_corner
    kids_games kids_school kids_questions kids_questions_topic kids_questions_print halaqa_schedule
    kids_worksheets kids_worksheet weekly_quiz journey quran_tracker quran_tasmee
    quran_certificate quran_ayah quran_juz_index quran_tafsir_index quran_topics quran_pages quran_page
    quran_search quran_review kids_nawawi kids_nawawi_hadith adhkar_index
    adhkar_tasbeeh surah_hifz_index course_final c_final ramadan_competition
    quran_surah_tajweed tajweed_index word_guide link_to_us
'''.split())


# صفحات قراءة وكويز: بلا إعلانات تلقائية (جوجل بتحطها جوه النص وفوق الخيارات)،
# وبدلها وحدات يدوية في مكان ثابت ومكتوب فوقها «إعلانات»، بعد المحتوى مش جواه.
MANUAL_AD_PAGES = frozenset('adhkar_page kids_surah_quiz kids_adab kids_adhkar'.split())


# وحدة العرض (ADSENSE_SLOTS['display']): وحدة واحدة في كل صفحة عليها إعلانات. بانر رفيع تحت عنوان الصفحة
# في صفحات القراءة والأدوات والوظائف، وبعد المحتوى في: صفحات الحجز والتعريف (ماتشدّش الزائر بعيد عن الحجز)،
# والصفحات التفاعلية والألعاب والفورمات (منعًا للضغط بالغلط)، وصفحات الإعلانات اليدوية (MANUAL_AD_PAGES).
DISPLAY_AD_AT_END = frozenset('''
    home pricing program_page country_page countries courses_index c_landing tajweed_course ramadan
    about quality_standards link_to_us privacy terms editorial_policy site_index
    ask level_test juz_amma_challenge kids_games weekly_quiz quran_tasmee quran_review adhkar_tasbeeh
    quran_tracker journey ramadan_competition course_final c_final quran_search quran_certificate
'''.split())


def ads(request):
    """رقم ناشر أدسنس وأرقام الوحدات الإعلانية للقوالب"""
    from django.conf import settings
    match = getattr(request, 'resolver_match', None)
    name = getattr(match, 'url_name', '') or ''
    public_content = (
        name.removeprefix('en_').removeprefix('fr_') in AUTO_AD_PAGES
        or getattr(match, 'view_name', '') in {'careers:list', 'careers:apply'}
    )
    manual = not public_content and name.removeprefix('en_').removeprefix('fr_') in MANUAL_AD_PAGES
    # فريق الموقع مايشوفش إعلانات: مشاهدات وضغطات صاحب الموقع بتتحسب زيارات غير صالحة
    if (public_content or manual) and getattr(getattr(request, 'user', None), 'is_staff', False):
        public_content = manual = False
    display = ''
    if (public_content or manual) and settings.ADSENSE_SLOTS.get('display'):
        display = 'end' if manual or name.removeprefix('en_').removeprefix('fr_') in DISPLAY_AD_AT_END else 'top'
    return {'AUTO_ADS': public_content, 'MANUAL_ADS': manual, 'DISPLAY_AD': display,
            'ADSENSE_CLIENT': settings.ADSENSE_CLIENT, 'ADSENSE_SLOTS': settings.ADSENSE_SLOTS}
