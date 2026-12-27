"""تنسيق المقالات والإجابات بشكل آمن.

الأدمن بيكتب نص عادي، وممكن يستخدم علامات بسيطة:
  ## عنوان رئيسي        ### عنوان فرعي     #### عنوان أصغر
  - عنصر في قائمة       1. عنصر مرقّم
  > اقتباس أو تنبيه     **كلام بخط عريض**
  [نص اللينك](/quran/18/)    ﴿آية﴾ بتتكتب بخط المصحف
  | عمود | عمود |  (جدول، أول صف هو العناوين)
وأي HTML بيتكتب بيظهر نص عادي (escape)، فمفيش خطر من الكود.
المقالات القديمة المكتوبة نص عادي بتظهر زي ما هي (فقرات)."""
import re
from functools import lru_cache
from pathlib import Path

from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

_BOLD = re.compile(r'\*\*(.+?)\*\*')
_ITAL = re.compile(r'(?<![*\w])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![*\w])')
_LINK = re.compile(r'\[([^\]\n]+)\]\(((?:/|https://)[^\s)]*)\)')
_AYAH = re.compile(r'﴿([^﴾\n]+)﴾')
_OL = re.compile(r'^\d+[.)]\s+')


def _slug(text, used):
    base = re.sub(r'[^\w؀-ۿ]+', '-', text).strip('-')[:60] or 'section'
    s, i = base, 2
    while s in used:
        s, i = f'{base}-{i}', i + 1
    used.add(s)
    return s


def _inline(text):
    t = escape(text)
    t = _BOLD.sub(r'<strong>\1</strong>', t)
    t = _ITAL.sub(r'<em>\1</em>', t)

    def link(m):
        url = m.group(2)
        ext = url.startswith('https://') and 'alagme.com' not in url
        rel = ' rel="noopener" target="_blank"' if ext else ''
        return f'<a href="{url}"{rel}>{m.group(1)}</a>'
    t = _LINK.sub(link, t)
    t = _AYAH.sub(r'<span class="qv">﴿\1﴾</span>', t)
    return t


def _parse(text):
    lines = (text or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')
    out, toc, used = [], [], set()
    para, lst, table, quote = [], None, [], []

    def flush_para():
        if para:
            out.append('<p>' + '<br>'.join(_inline(x) for x in para) + '</p>')
            para.clear()

    def flush_list():
        nonlocal lst
        if lst:
            tag, items = lst
            out.append(f'<{tag}>' + ''.join(f'<li>{_inline(i)}</li>' for i in items) + f'</{tag}>')
            lst = None

    def flush_table():
        if table:
            rows = [r for r in table if not re.fullmatch(r'[\s|:\-]+', r)]
            cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in rows]
            if cells:
                head = ''.join(f'<th scope="col">{_inline(c)}</th>' for c in cells[0])
                body = ''.join('<tr>' + ''.join(f'<td>{_inline(c)}</td>' for c in r) + '</tr>' for r in cells[1:])
                out.append(f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            table.clear()

    def flush_quote():
        if quote:
            out.append('<blockquote>' + '<br>'.join(_inline(q) for q in quote) + '</blockquote>')
            quote.clear()

    def flush_all():
        flush_para(); flush_list(); flush_table(); flush_quote()

    for raw in lines:
        line = raw.strip()
        if not line:
            flush_all()
            continue
        if line.startswith(('#### ', '### ', '## ')):
            flush_all()
            level = len(line.split(' ', 1)[0])
            title = line[level + 1:].strip()
            sid = _slug(title, used)
            if level == 2:
                toc.append((sid, re.sub(r'^\d+[.)]\s*', '', title)))
            out.append(f'<h{level} id="{sid}">{_inline(title)}</h{level}>')
            continue
        if line.startswith('|'):
            flush_para(); flush_list(); flush_quote()
            table.append(line)
            continue
        if line.startswith('> ') or line == '>':
            flush_para(); flush_list(); flush_table()
            quote.append(line[2:])
            continue
        if line.startswith(('- ', '• ', '* ')) or _OL.match(line):
            flush_para(); flush_table(); flush_quote()
            tag = 'ol' if _OL.match(line) else 'ul'
            item = _OL.sub('', line) if tag == 'ol' else line[2:]
            if lst and lst[0] != tag:
                flush_list()
            if not lst:
                lst = (tag, [])
            lst[1].append(item)
            continue
        flush_list(); flush_table(); flush_quote()
        para.append(line)
    flush_all()
    return '\n'.join(out), toc


@register.filter
def rich(text):
    return mark_safe(_parse(text)[0])


@register.filter(is_safe=True)
def local_booking_links(html, english):
    """Keep legacy inline links in the language of the rendered article."""
    if not english:
        return html
    return re.sub(r'(<a href=")/contact/(?=["?#])', r'\1/en/contact/', html)


@register.filter
def toc(text):
    """قائمة [(id, عنوان)] بعناوين ## عشان فهرس المقال"""
    return _parse(text)[1]


@register.filter
def plain(text):
    """نص من غير علامات التنسيق (للوصف وschema)"""
    t = re.sub(r'^\s*(#{2,4}|[-•*>]|\d+[.)])\s+', '', text or '', flags=re.M)
    t = _BOLD.sub(r'\1', t)
    t = _ITAL.sub(r'\1', t)
    t = _LINK.sub(r'\1', t)
    # الجداول: صف الفاصل (|---|) بيتشال، وباقي الصفوف بتتحول لسطر "خلية - خلية" بدل ما تضيع
    # (قبل كده كانت بتتمسح كلها، فإجابات زي "أمثلة:" كانت بتظهر في Schema من غير الأمثلة)
    t = re.sub(r'^[ \t]*\|[ \t|:\-]+\|[ \t]*$', '', t, flags=re.M)
    t = re.sub(r'^[ \t]*\|(.*)\|[ \t]*$', lambda m: ' - '.join(c.strip() for c in m.group(1).split('|') if c.strip()),
               t, flags=re.M)
    t = _AYAH.sub(r'﴿\1﴾', t)
    return re.sub(r'\n{2,}', '\n', t).strip()


_LATIN = re.compile(r'[A-Za-z]')
_ARABIC = re.compile(r'[\u0600-\u06FF]')


@register.filter
def is_latin(text):
    """True لو النص إنجليزي في الغالب (عشان نظبط lang و dir للصفحة)"""
    t = text or ''
    return len(_LATIN.findall(t)) > len(_ARABIC.findall(t))


# اسم التصنيف للمقالات الإنجليزية جوه تصنيف اسمه عربي (بيظهر في مسار التنقل في نتائج جوجل)
EN_CATEGORY_NAMES = {'tajweed': 'Tajweed', 'hifz': 'Quran Memorization', 'kids': 'Quran for Kids',
                     'quran-life': 'Life with the Quran'}


@register.filter
def category_name(post):
    """اسم تصنيف المقال بلغة المقال: «أحكام التجويد» للعربي و«Tajweed» للإنجليزي"""
    cat = getattr(post, 'category', None)
    if not cat:
        return ''
    if is_latin(post.title) and not is_latin(cat.name):
        return EN_CATEGORY_NAMES.get(cat.slug, cat.name)
    return cat.name


@register.filter
def translation_of(slug):
    """رابط المقال المترجم (عربي ⇄ إنجليزي) لو موجود في content_seed"""
    try:
        from content_seed import translation_pairs
        return translation_pairs().get(slug, '')
    except Exception:
        return ''


_TITLE_CUTS = re.compile(r'\s*(?:[:،,؛;|]|\s[-–—]\s)\s*')
SERP_MAX = 62
_COMPILATION = re.compile(r'^[^:]{8,70}:\s+(.{8,}?)(?:(?<!More),?\s+and More|\s+وغيرها|\s+والمزيد)$')


def serp_title(title, limit=SERP_MAX):
    """العنوان الطويل جوجل بيقصه في نص كلمة ويحط «...»، وده بيقلل النقرات.
    هنا بنقصه إحنا عند آخر فاصلة/نقطتين قبل الحد، فيظهر جملة كاملة وكلمة البحث في أوله.
    عنوان المقال (H1) نفسه بيفضل كامل جوه الصفحة."""
    title = (title or '').strip()
    # مقالات التجميع: «تصنيف عام: موضوع 1، موضوع 2 وغيرها». القص عند النقطتين كان بيسيب التصنيف العام بس،
    # فصفحات كتير بتطلع في جوجل بنفس العنوان. هنا الموضوع الحقيقي هو اللي يتصدر.
    m = _COMPILATION.match(title)
    if m:
        title = m.group(1).strip()
    if len(title) <= limit:
        return title
    best = None
    for m in _TITLE_CUTS.finditer(title):
        if m.start() <= limit:
            best = m.start()
    if best is None or best < 38:  # القص هيشيل معظم المعنى: نسيبه كامل أحسن
        return title
    out = title[:best].rstrip(' :،,؛;|-–—')
    if out.count('«') > out.count('»'):  # ماينفعش نقص في نص آية/اقتباس: نسيبه كامل وجوجل يتصرف
        return title
    return out


@register.filter
def seo_title(title, suffix=''):
    """يضيف اسم الموقع للعنوان بس لو فيه مكان (جوجل بيقص العناوين بعد ~60 حرف)."""
    title = serp_title(title)
    if suffix and len(title) + len(suffix) + 3 <= 60:
        return f'{title} | {suffix}'
    return title


_COVER_RE = re.compile(r'/static/images/blog/([\w-]+)\.jpg$')


@lru_cache(maxsize=1024)
def _thumb_exists(stem):
    from django.conf import settings
    return (Path(settings.BASE_DIR) / 'static' / 'images' / 'blog' / 'thumbs' / f'{stem}.webp').exists()


@register.filter
def study_cover(slug):
    from blog.word_guides import COMPANIONS
    return COMPANIONS.get(slug)


@register.filter
def card_img(url):
    """نسخة WebP خفيفة (640px) من غلاف المقال للكروت، لو موجودة."""
    m = _COVER_RE.search(url or '')
    if m and _thumb_exists(m.group(1)):
        return url[:m.start()] + f'/static/images/blog/thumbs/{m.group(1)}.webp'
    return url


TITLE_MAX = 60
DESC_MIN, DESC_MAX = 120, 160
_DESC_TAIL = ' مؤسسة العجمي لتحفيظ القرآن الكريم وتعليم التجويد أونلاين للأطفال والكبار.'


_DANGLING = {'في', 'من', 'على', 'عن', 'إلى', 'الى', 'أن', 'و', 'أو', 'ثم', 'مع', 'بين', 'التي', 'الذي', 'لا',
             'and', 'or', 'to', 'the', 'of', 'a', 'an', 'in', 'for', 'with', 'how', 'why', 'what'}


def _clip_words(text, limit):
    if len(text) <= limit:
        return text
    cut = text[:limit + 1]
    sp = cut.rfind(' ')
    out = (cut[:sp] if sp > limit * 0.6 else text[:limit])
    if out.count('(') > out.count(')'):
        out = out[:out.rfind('(')]
    words = out.split()
    while len(words) > 3 and (words[-1].lower() in _DANGLING or words[-1].startswith('و') and len(words[-1]) <= 2):
        words.pop()
    return ' '.join(words).rstrip(' ،,:-–|')


def _unesc(v):
    import html as _h
    return _h.unescape(str(v or ''))


@register.filter
def seo_clip_title(title):
    """عنوان الصفحة في <title> مايزيدش عن 60 حرف (Bing وجوجل بيعلموا على الأطول ويقصّوه).
    بنشيل اسم الموقع الأول، وبعدين ناخد الجزء اللي قبل «:» لو كافي، وإلا نقص على كلمة."""
    return mark_safe(escape(_clip_title(_unesc(title))))


_EN_DANGLING = {'a', 'an', 'the', 'of', 'to', 'in', 'on', 'for', 'and', 'or', 'with', 'is', 'are', 'was', 'were', 'how', 'what', 'why', 'from', 'by', 'that', 'which'}


def _clip_title(title):
    t = ' '.join(title.split())
    if len(t) <= TITLE_MAX:
        return t
    if ' | ' in t:
        t = t.rsplit(' | ', 1)[0].strip()
        if len(t) <= TITLE_MAX:
            return t
    merged = re.match(r'^(.+?):\s*(.+?)\s+(?:وغيرها|and More)$', t)
    if merged:
        # الصفحات الشاملة (المدموجة) عناوينها «المجموعة: أول مقال وغيرها» والمجموعة متكررة بين صفحات كتير،
        # فلازم يدخل جزء من العنوان الفرعي عشان <title> مايتكررش.
        head, sub = merged.group(1).strip(), merged.group(2).strip()
        room = TITLE_MAX - len(head) - 2
        words, out = sub.split(), []
        for w in words:
            if len(' '.join(out + [w])) > room:
                break
            out.append(w)
        while len(out) > 1 and (out[-1].lower() in _DANGLING or out[-1].lower() in _EN_DANGLING or out[-1].startswith('و') and len(out[-1]) <= 2):
            out.pop()
        clipped = ' '.join(out)
        if len(out) < len(words):
            # لو العنوان الفرعي قائمة «أ، ب، ج» نقف عند آخر عنصر كامل بدل ما نقص كلمة في النص
            for sep in ('،', ','):
                if sep in clipped:
                    clipped = clipped.rsplit(sep, 1)[0]
                    break
        if room >= 28 and clipped:
            return f'{head}: ' + clipped.rstrip(' ،,:-–|(')
        return _clip_words(sub, TITLE_MAX)
    for sep in (':', '؟', '?', ' - ', '،'):
        if sep in t:
            head, rest = t.split(sep, 1)
            head = head.strip() + (sep if sep in '؟?' else '')
            if 20 <= len(head) <= TITLE_MAX:
                if len(head) < 35 and sep == ':':
                    # نحاول نحتفظ بجزء من العنوان الفرعي لحد أول «،» أو «(» لو يدخل في 60
                    sub = re.split(r'[،(]', rest.strip(), 1)[0].strip()
                    if sub and len(head) + 2 + len(sub) <= TITLE_MAX:
                        return f'{head}: {sub}'
                    # العنوان الفرعي طويل: ناخد منه كلمات لحد ما نكمّل 60 (بدل عنوان قصير زي «سورة الواقعة للأطفال»)
                    out = []
                    for w in (sub or rest.strip()).split():
                        if len(head) + 2 + len(' '.join(out + [w])) > TITLE_MAX:
                            break
                        out.append(w)
                    while out and (out[-1].lower() in _DANGLING or out[-1].lower() in _EN_DANGLING
                                   or out[-1].startswith('و') and len(out[-1]) <= 2):
                        out.pop()
                    if len(out) >= 3 and out[-1].startswith('و') and len(' '.join(out)) < len((sub or rest).strip()):
                        out.pop()  # «والنار ومعاني…» مقطوعة: نقف قبل حرف العطف
                    if len(out) >= 2:
                        return f'{head}: ' + ' '.join(out).rstrip(' ،,:-–|(')
                return head
    return _clip_words(t, TITLE_MAX)


@register.filter
def seo_fill_desc(desc):
    """الوصف بين 120 و160 حرف: لو قصير نكمّله بتعريف الموقع، ولو طويل نقصه على كلمة."""
    return mark_safe(escape(_fill_desc(_unesc(desc))))


def _fill_desc(desc):
    d = ' '.join(desc.split())
    if len(d) < DESC_MIN:
        if d and d[-1] not in '.!؟?':
            d += '.'
        d = (d + _DESC_TAIL).strip()
        if len(d) < DESC_MIN:
            d += ' احجز حلقة تجريبية مجانية الآن.'
    return _clip_words(d, DESC_MAX)


_FAQ_H2 = re.compile(r'^##\s+(?:أسئلة|الأسئلة|Frequently Asked|FAQ|Common Questions)', re.I)


def _plain(md):
    md = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', md)
    md = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', md)
    md = re.sub(r'\*\*|__|`', '', md)
    md = re.sub(r'^\s*(?:[-*]|\d+\.)\s+', '', md, flags=re.M)
    return ' '.join(md.split())


@lru_cache(maxsize=512)
def _faq_items(text, limit=15):
    items, in_faq, q, ans = [], False, None, []

    def flush():
        if q and ans:
            a = _plain('\n'.join(ans))
            if a:
                items.append((_plain(q), a))
    for line in (text or '').split('\n'):
        if line.startswith('## '):
            flush(); q, ans = None, []
            in_faq = bool(_FAQ_H2.match(line))
        elif in_faq and line.startswith('### '):
            flush(); q, ans = line[4:].strip(), []
        elif in_faq and q:
            ans.append(line)
    flush()
    seen, out = set(), []
    for qq, a in items:
        if qq not in seen:
            seen.add(qq); out.append((qq, a))
    return tuple(out[:limit])


@register.filter
def faq_jsonld(text):
    """FAQPage JSON-LD من قسم «أسئلة شائعة» في المقال (سؤال ### وإجابته تحته) — ظاهر في الصفحة فعلًا."""
    import json
    items = _faq_items(text or '')
    if len(items) < 2:
        return ''
    data = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}
    js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    return mark_safe(f'<script type="application/ld+json">{js}</script>')


@register.filter
def ayat_n(n):
    """عدد الآيات بصياغته الصحيحة: آية واحدة، آيتان، 3-10 آيات، 11 آية فأكثر"""
    from learning.quran import ayat_text
    return ayat_text(n)


@register.filter
def places(n):
    """عدد المواضع: موضع واحد، موضعين، 3 مواضع، 11 موضع"""
    from learning.tajweed import places as _p
    try:
        return _p(n)
    except (TypeError, ValueError):
        return n


@register.filter
def ayah_count(n):
    """عدد آيات السورة رقم n (للمشغل الصوتي في المقالات)"""
    try:
        from learning.quran import ayah_count as _c
        return _c(int(n))
    except Exception:
        return 0


@register.filter
def mid_cta(html, cta_html):
    """يحط دعوة الحجز في نص المقال تقريبًا (قبل أقرب عنوان h2 للنص) - لو المقال طويل كفاية."""
    html = str(html)
    starts = [m.start() for m in re.finditer(r'<h2[\s>]', html)]
    if len(html) < 6000 or len(starts) < 4:
        return mark_safe(html)
    mid = len(html) // 2
    k = min(starts[1:-1], key=lambda i: abs(i - mid))
    return mark_safe(html[:k] + str(cta_html) + html[k:])


def _reading_cuts(html, mode):
    """Choose breaks in rendered content by reading length, ignoring tag and audio markup."""
    from core.cardify import top_level_blocks
    blocks = list(top_level_blocks(html))
    headings = [pos for tag, pos in blocks if tag == 'h2']
    candidates = []
    words = 0
    for i, (tag, start) in enumerate(blocks):
        end = blocks[i+1][1] if i+1 < len(blocks) else len(html)
        if i and blocks[i-1][0] in ('p', 'ul', 'ol', 'blockquote', 'div') and tag in ('p', 'h2', 'h3', 'h4'):
            before = blocks[i-1][1]
            if 'data-cta="mid"' not in html[before:end]:
                candidates.append((start, words, tag))
        words += len(re.sub(r'<[^>]*>', ' ', html[start:end]).split())

    # Fewer, calmer ads: one reading break in answers and most articles, two only in long articles.
    # Keep the beginning, end, and at least a full section of text between placements.
    if mode == 'answer' or words >= 1200:
        if mode == 'answer':
            targets, margin, gap = (.5,), 85, 125
        elif words >= 2200:
            targets, margin, gap = (.36, .72), 150, 400
        else:
            targets, margin, gap = (.5,), 150, 280
        positions = []
        last = -gap
        for target in targets:
            options = [(abs(n - words * target) + (0 if tag == 'h2' else 32), pos, n)
                       for pos, n, tag in candidates if margin <= n <= words - margin and n >= last + gap]
            if options:
                _, pos, last = min(options)
                positions.append(pos)
        if positions or words >= 300:
            return positions

    def free(i):
        return 'data-cta="mid"' not in html[headings[i - 1]:headings[i + 1]]

    first = next((i for i in range(1, len(headings) - 1) if free(i)), None)
    if mode == 'answer' or first is None:
        if candidates:
            return [min(candidates, key=lambda item: abs(item[1] - words / 2))[0]]
        return [len(html)] if len(html) >= 100 and '</p>' in html and mode != 'answer' else []
    return [headings[first]]


def reading_sections(html, mode='article'):
    """Only used on rendered, already escaped rich text. Never split a list or table."""
    from django.conf import settings
    text = str(html)
    cuts = _reading_cuts(text, mode) if mode and settings.ADSENSE_SLOTS.get('in_article') else []
    return [mark_safe(text[a:b]) for a, b in zip([0] + cuts, cuts + [len(text)])]


@register.simple_tag(takes_context=True)
def answer_sections(context, html, question):
    mode = 'answer' if context.get('AUTO_ADS') and question.is_indexable else ''
    return reading_sections(html, mode)


@register.filter
def in_article_ad(html, mode="article"):
    from django.conf import settings
    from django.template.loader import render_to_string

    sections = reading_sections(html, mode)
    if mode == 'cards':
        sections = [cardify(s) for s in sections]
    if len(sections) < 2:
        return sections[0]
    ad = render_to_string('includes/ad_in_article.html', {
        'ADSENSE_CLIENT': settings.ADSENSE_CLIENT, 'ADSENSE_SLOTS': settings.ADSENSE_SLOTS,
    })
    return mark_safe(ad.join(sections))


@register.filter
def quran_json(n):
    """رابط ملف نص السورة (static/quran/N.json) بعد التجزئة - للاختبار التفاعلي"""
    from django.contrib.staticfiles.storage import staticfiles_storage
    try:
        return staticfiles_storage.url(f'quran/{int(n)}.json')
    except Exception:
        return ''


_AYAH_REF_AR = None


@register.filter
def ayah_audio(html):
    """زرار «استمع» جنب كل آية متكتبة في المقال (﴿...﴾ [السورة: 5] أو (Quran 2:255)) بصوت الحصري
    من نفس مصدر صوت المصحف. static/js/ayah-audio.js بيشغّل الآيات ورا بعض لو المرجع مدى (حد أقصى 10)."""
    import re as _re
    from learning import quran
    global _AYAH_REF_AR
    if _AYAH_REF_AR is None:
        names = {s['name']: s['id'] for s in quran.index()}
        _AYAH_REF_AR = (names, _re.compile(r'\[(' + '|'.join(map(_re.escape, sorted(names, key=len, reverse=True)))
                                              + r'): (\d+)(?:-(\d+))?\]'))
    names, rx_ar = _AYAH_REF_AR
    rx_en = _re.compile(r'\(Quran (\d+):(\d+)(?:-(\d+))?\)')

    def button(s, a, b, label):
        a, b = int(a), int(b or a)
        if not (1 <= s <= 114 and 1 <= a <= b <= quran.ayah_count(s)) or b - a > 9:
            return ''
        srcs = ' '.join(quran.audio_url(quran.DEFAULT_RECITER, s, i) for i in range(a, b + 1))
        return f' <button type="button" class="ayah-play" data-src="{srcs}" aria-label="{label}">▶</button>'

    linked = set()

    def ar(m):
        # المرجع نفسه بيبقى لينك لصفحة الآية (تفسيرها)، أول مرة بس لكل آية في المقال
        s, a = names[m.group(1)], int(m.group(2))
        ref = m.group(0)
        if (s, a) not in linked and 1 <= a <= quran.ayah_count(s):
            linked.add((s, a))
            ref = f'[<a class="ayah-ref" href="/quran/{s}/{a}/" title="تفسير الآية">{ref[1:-1]}</a>]'
        return ref + button(s, m.group(2), m.group(3), 'استمع للآية')
    html = rx_ar.sub(ar, str(html))
    html = rx_en.sub(lambda m: m.group(0) + button(int(m.group(1)), m.group(2), m.group(3), 'Listen'), html)
    return mark_safe(_example_buttons(html))


_EXAMPLE_RX = re.compile(r'﴿([^﴾<]{1,200})﴾(?!\s*(?:\[|\(|<button))')
_NO_BUTTON_TAGS = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'a', 'button', 'script', 'style', 'title', 'option', 'textarea'}
MAX_EXAMPLE_BUTTONS = 150


def _example_buttons(html):
    """الأمثلة اللي من غير مرجع (﴿نُوحِيهَآ﴾ في مقالات التجويد): زرار ▶ صغير يسمّع الآية اللي فيها المثال.
    الآية بتتحدد بـ learning.quran.locate_example (تطابق بالتشكيل للكلمة الواحدة)، ولو مالقيناهاش مفيش زرار.
    مرة واحدة لكل مثال في الصفحة، ومش جوه عنوان أو لينك أو زرار."""
    from learning import quran
    names = {m['id']: m['name'] for m in quran.index()}
    parts = re.split(r'(<[^>]+>)', html)
    stack, seen, count = [], set(), 0

    def add(m):
        nonlocal count
        phrase = m.group(1)
        key = phrase.strip()
        if count >= MAX_EXAMPLE_BUTTONS or key in seen:
            return m.group(0)
        seen.add(key)
        ref = quran.locate_example(key)
        if not ref:
            return m.group(0)
        count += 1
        s, a = ref
        src = quran.audio_url(quran.DEFAULT_RECITER, s, a)
        label = f'استمع للمثال في سورة {names[s]} آية {a}'
        # \u2060 (word joiner): الزرار مايتفصلش عن الكلمة في سطر لوحده
        return (m.group(0) + '\u2060' + f'<button type="button" class="ayah-play ex" data-src="{src}" '
                f'aria-label="{label}" title="سورة {names[s]}: {a}">▶</button>')

    for i, part in enumerate(parts):
        if part.startswith('<'):
            tag = re.match(r'</?\s*([a-zA-Z0-9]+)', part)
            if tag:
                name = tag.group(1).lower()
                if name in _NO_BUTTON_TAGS:
                    if part.startswith('</'):
                        if name in stack:
                            stack.reverse(); stack.remove(name); stack.reverse()
                    elif not part.endswith('/>'):
                        stack.append(name)
            continue
        if not stack and '﴿' in part:
            parts[i] = _EXAMPLE_RX.sub(add, part)
    return ''.join(parts)


@register.filter
def ayah_links(html):
    """زي ayah_audio بس من غير زرار الصوت: مرجع الآية [السورة: N] يبقى لينك لصفحة تفسيرها (أول مرة لكل آية).
    للأسئلة والأجوبة ودروس الكورسات."""
    from learning import quran
    ayah_audio(' ')   # يجهّز الـ regex المشترك
    names, rx_ar = _AYAH_REF_AR
    linked = set()

    def ar(m):
        s, a = names[m.group(1)], int(m.group(2))
        if (s, a) in linked or not 1 <= a <= quran.ayah_count(s):
            return m.group(0)
        linked.add((s, a))
        return f'[<a class="ayah-ref" href="/quran/{s}/{a}/" title="تفسير الآية">{m.group(0)[1:-1]}</a>]'
    return mark_safe(rx_ar.sub(ar, str(html)))


_SURAH_RX = None


@register.filter
def surah_links(html, limit=8):
    """أول ذكر لـ «سورة البقرة» (مثلًا) في النص يبقى لينك لصفحة السورة. مش جوه لينك أو عنوان أو سكريبت،
    ومرة واحدة لكل سورة، وبحد أقصى limit لينك في الصفحة."""
    import re
    from learning import quran
    global _SURAH_RX
    if _SURAH_RX is None:
        names = {m['name']: m['id'] for m in quran.index()}
        alt = '|'.join(re.escape(n) for n in sorted(names, key=len, reverse=True))
        _SURAH_RX = (names, re.compile(r'سورة\s+(' + alt + r')(?![ء-ي])'))
    names, rx = _SURAH_RX
    parts = re.split(r'(<[^>]+>)', str(html))
    skip, done, count = 0, set(), 0
    for i, part in enumerate(parts):
        if part.startswith('<'):
            tag = re.match(r'<\s*(/?)\s*([a-zA-Z0-9]+)', part)
            if tag and tag.group(2).lower() in ('a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'script', 'style', 'button'):
                skip += -1 if tag.group(1) else 1
                skip = max(skip, 0)
            continue
        if skip or count >= limit or 'سورة' not in part:
            continue

        def rep(m):
            nonlocal count
            n = names[m.group(1)]
            if n in done or count >= limit:
                return m.group(0)
            done.add(n)
            count += 1
            return f'<a class="surah-ref" href="/quran/{n}/">{m.group(0)}</a>'
        parts[i] = rx.sub(rep, part)
    return mark_safe(''.join(parts))


@register.filter(is_safe=True)
def cardify(value):
    """كل عنوان h2 واللي تحته يبقى كارت (core/cardify.py)"""
    from core.cardify import cardify as _cardify
    return _cardify(value)


_PAGE_HEAD = re.compile(r'<header\b[^>]*\bclass="(?:[^"]*\s)?page-head(?:\s[^"]*)?"[^>]*>', re.I)
_HEADER_TAG = re.compile(r'<(/?)header\b', re.I)
# صورة المقال طالعة لفوق على العنوان (margin سالب): البانر ييجي بعدها مش بينهم
_COVER_AFTER_HEAD = re.compile(r'\s*<div class="container"><figure class="article-cover"[\s\S]*?</figure>\s*</div>')


def _after_page_head(html):
    """مكان نهاية <header class="page-head"> الأول (عنوان الصفحة)، أو None"""
    m = _PAGE_HEAD.search(html)
    if not m:
        return None
    depth = 1
    for tag in _HEADER_TAG.finditer(html, m.end()):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            end = html.find('>', tag.end())
            if end == -1:
                return None
            cover = _COVER_AFTER_HEAD.match(html, end + 1)
            return cover.end() if cover else end + 1
    return None


def _ads_switched_off(context):
    """الصفحة قافلة الإعلانات ({% block adsense %}{% endblock %} فاضي، زي 404 والدخول والتواصل)"""
    from django.template.base import TextNode
    from django.template.loader_tags import BLOCK_CONTEXT_KEY
    blocks = context.render_context.get(BLOCK_CONTEXT_KEY)
    block = blocks.get_block('adsense') if blocks else None
    return block is not None and all(isinstance(n, TextNode) and not n.s.strip() for n in block.nodelist)


class DisplayAdNode(template.Node):
    def __init__(self, nodelist):
        self.nodelist = nodelist

    def render(self, context):
        html = self.nodelist.render(context)
        where = context.get('DISPLAY_AD')
        if not where or _ads_switched_off(context):
            return html
        engine = context.template.engine
        if where == 'top':
            pos = _after_page_head(html)
            if pos is not None:
                return mark_safe(html[:pos] + engine.get_template('includes/ad_top.html').render(context) + html[pos:])
        return mark_safe(html + engine.get_template('includes/ad_end.html').render(context))


@register.tag
def with_display_ad(parser, token):
    """{% with_display_ad %}محتوى الصفحة{% endwith_display_ad %}: وحدة العرض الواحدة في مكانها (انظر ads() في context_processors)"""
    nodelist = parser.parse(('endwith_display_ad',))
    parser.delete_first_token()
    return DisplayAdNode(nodelist)


@register.simple_tag
def amp_display_ad(html, mode='article', en=False):
    """صفحات AMP: وحدة العرض في أول وقفة قراءة في النص (نفس منطق الإعلان داخل المقال)، أو بعده لو قصير"""
    from django.conf import settings
    from django.template.loader import render_to_string
    text = str(html)
    if not settings.ADSENSE_SLOTS.get('display'):
        return mark_safe(text)
    ad = render_to_string('includes/amp_display_ad.html', {
        'ADSENSE_CLIENT': settings.ADSENSE_CLIENT, 'ADSENSE_SLOTS': settings.ADSENSE_SLOTS, 'en': en})
    cuts = _reading_cuts(text, mode)
    pos = cuts[0] if cuts else len(text)
    return mark_safe(text[:pos] + ad + text[pos:])
