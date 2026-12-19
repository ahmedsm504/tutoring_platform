"""أدوات قابلة للتضمين (iframe) في مواقع تانية + صفحة «اربط بنا».
الـ iframe صفحة صغيرة ثابتة (noindex) فيها رابط ظاهر لأداة الموقع الكاملة، وكود التضمين نفسه
بيحط رابط نصي تحت الـ iframe، فكل موقع يستخدمها بيديك رابط."""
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
               'full': '/en/ramadan/', 'desc': 'Days left until Ramadan, and how many pages a day finish the Quran once, twice or three times in it.'},
    },
    'hifz': {
        'ar': {'title': 'حاسبة حفظ القرآن', 'link_text': 'خطة حفظ القرآن من مؤسسة العجمي', 'full': '/quran/hifz-plan/',
               'desc': 'احسب كم تحفظ يوميًا لتحفظ القرآن كاملًا في المدة التي تناسبك.'},
        'en': {'title': 'Quran Memorization Calculator', 'link_text': 'Quran Memorization Planner by Al-Agmi Quran Academy',
               'full': '/en/quran/memorization-planner/', 'desc': 'Work out how much to memorize a day to learn the whole Quran in your time frame.'},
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
        h = {'khatma': 380, 'ramadan': 390}.get(key, 400)
        code = (f'<iframe src="{src}" title="{t["title"]}" width="100%" height="{h}" '
                f'style="border:0;max-width:560px" loading="lazy"></iframe>\n'
                f'<p><a href="{site}{t["full"]}">{t["link_text"]}</a></p>')
        out.append({'key': key, 'title': t['title'], 'desc': t['desc'], 'src': src, 'code': code, 'height': h})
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
