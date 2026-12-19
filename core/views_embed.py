"""Embeddable Quran tools and optional, visible links to the full resources."""
from django.conf import settings
from django.shortcuts import render
from django.views.decorators.clickjacking import xframe_options_exempt
from django.views.decorators.http import require_GET

TOOLS = {
    'khatma': {
        'ar': {'title': 'حاسبة ختم القرآن', 'link_text': 'حاسبة ختم القرآن من مؤسسة العجمي', 'full': '/quran/khatma/',
               'desc': 'احسب كم صفحة تقرأ يوميًا لتختم القرآن في المدة التي تريدها.'},
        'en': {'title': 'Quran Khatam Calculator', 'link_text': 'Quran Khatam Planner by Al-Agmi Quran Academy',
               'full': '/en/quran/khatam-planner/', 'desc': 'Work out how many pages to read a day to finish the Quran in the time you choose.'},
    },
    'ramadan': {
        'ar': {'title': 'عدّاد رمضان وجدول الختمة', 'link_text': 'صفحة رمضان من مؤسسة العجمي', 'full': '/ramadan/',
               'desc': 'كم يومًا بقي على رمضان، وكم صفحة تقرأ يوميًا لتختم القرآن فيه مرة أو مرتين أو ثلاثًا.'},
        'en': {'title': 'Ramadan Countdown and Khatam Plan', 'link_text': 'Ramadan Quran plan by Al-Agmi Quran Academy',
               'full': '/en/ramadan/', 'desc': 'Count down to Ramadan and plan one, two or three readings of the Quran.'},
    },
    'hifz': {
        'ar': {'title': 'حاسبة حفظ القرآن', 'link_text': 'خطة حفظ القرآن من مؤسسة العجمي', 'full': '/quran/hifz-plan/',
               'desc': 'احسب كم تحفظ يوميًا لتحفظ القرآن كاملًا في المدة التي تناسبك.'},
        'en': {'title': 'Quran Memorization Calculator', 'link_text': 'Quran Memorization Planner by Al-Agmi Quran Academy',
               'full': '/en/quran/memorization-planner/', 'desc': 'Find your daily memorization goal for the whole Quran.'},
    },
    'review': {
        'ar': {'title': 'حاسبة ورد المراجعة', 'link_text': 'مراجعة القرآن مع العجمي', 'full': '/quran/review/',
               'desc': 'وزّع الصفحات التي حفظتها على أيام المراجعة دون أن تفوّت صفحة.',
               'action': 'اختر السور التي تريد مراجعتها'},
        'en': {'title': 'Quran revision calculator', 'link_text': 'Quran revision with Al-Agmi (Arabic)',
               'full': '/quran/review/', 'desc': 'Spread the pages you know across your review days.',
               'action': 'Choose surahs to review (Arabic)'},
    },
    'halaqa': {
        'ar': {'title': 'حاسبة وقت التسميع', 'link_text': 'جدول حلقة التحفيظ من العجمي',
               'full': '/quran/halaqa-schedule/', 'desc': 'احسب نصيب كل طالب من وقت الحلقة بعد تخصيص وقت للشرح.',
               'action': 'أنشئ جدول الحلقة للطباعة'},
        'en': {'title': 'Recitation time calculator', 'link_text': 'Al-Agmi class planner (Arabic)',
               'full': '/quran/halaqa-schedule/', 'desc': 'Set aside teaching time and divide the rest equally among students.',
               'action': 'Create a printable class plan (Arabic)'},
    },
}


def _lang(request):
    return 'en' if request.GET.get('lang') == 'en' else 'ar'


@xframe_options_exempt
@require_GET
def embed_tool(request, tool):
    if tool not in TOOLS:
        from django.http import Http404
        raise Http404
    lang = _lang(request)
    site = settings.CANONICAL_URL.rstrip('/')
    t = TOOLS[tool][lang]
    from config.context_processors import RAMADAN_START
    resp = render(request, 'embed/tool.html', {
        'tool': tool, 'lang': lang, 't': t, 'full_url': site + t['full'], 'site': site,
        'ramadan_start': '%04d-%02d-%02d' % RAMADAN_START,
        'theme': request.GET.get('theme') if request.GET.get('theme') in ('dark',) else 'light'})
    resp['X-Robots-Tag'] = 'noindex, follow'
    return resp


def _snippets(lang):
    site = settings.CANONICAL_URL.rstrip('/')
    out = []
    for key, tool in TOOLS.items():
        t = tool[lang]
        src = f'{site}/embed/{key}/' + ('?lang=en' if lang == 'en' else '')
        h = 400 if key in ('hifz', 'ramadan') else 380
        if lang == 'en':
            h += 30
        code = (f'<iframe src="{src}" title="{t["title"]}" width="100%" height="{h}" '
                f'style="border:0;max-width:560px" loading="lazy"></iframe>')
        link = f'<a href="{site}{t["full"]}">{t["link_text"]}</a>'
        out.append({'key': key, 'title': t['title'], 'desc': t['desc'], 'src': src, 'code': code,
                    'link': link, 'height': h})
    return out


def link_to_us(request, lang='ar'):
    site = settings.CANONICAL_URL.rstrip('/')
    home = site + ('/en/' if lang == 'en' else '/')
    name = 'Al-Agmi Quran Academy' if lang == 'en' else 'مؤسسة العجمي'
    text_links = [
        (home, name),
        (site + ('/en/quran/' if lang == 'en' else '/quran/'),
         'Read and listen to the Quran online' if lang == 'en' else 'القرآن الكريم مكتوبًا مع الاستماع'),
        (site + ('/en/tajweed-course/' if lang == 'en' else '/tajweed-course/'),
         'Free Tajweed course' if lang == 'en' else 'دورة تجويد مجانية'),
    ]
    snippets = [{'url': u, 'text': tx, 'code': f'<a href="{u}">{tx}</a>'} for u, tx in text_links]
    ctx = {'lang': lang, 'LANG': lang, 'embeds': _snippets(lang), 'snippets': snippets,
           'home': home, 'name': name, 'site': site}
    return render(request, 'core/link_to_us.html', ctx)


def link_to_us_en(request):
    return link_to_us(request, 'en')
