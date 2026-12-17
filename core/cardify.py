"""بيقسم نص الصفحة (المقالات وصفحات "من نحن" والسياسات...) لكروت: كل عنوان
<h2> وكل اللي تحته لحد العنوان اللي بعده بيبقى كارت لوحده، واللي قبل أول عنوان
(المقدمة) كارت لوحده. التقسيم على العناوين اللي في المستوى الأول بس، فأي <h2>
جوه عنصر تاني (جدول، div...) بيفضل مكانه ومايكسرش الـHTML."""
import re

from django.utils.safestring import mark_safe

_TAG = re.compile(r'<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<(/?)([a-zA-Z][a-zA-Z0-9-]*)\b[^>]*?(/?)>', re.S | re.I)
_VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


def top_level_blocks(html):
    """Yield (tag, offset) for outermost blocks in rendered rich content."""
    depth = 0
    for m in _TAG.finditer(html):
        closing, name, selfclose = m.group(1), m.group(2), m.group(3)
        if not name:  # تعليق أو سكريبت كامل
            continue
        name = name.lower()
        if name in _VOID or selfclose:
            continue
        if closing:
            depth = max(0, depth - 1)
        else:
            if depth == 0:
                yield name, m.start()
            depth += 1


def _has_content(chunk):
    text = re.sub(r'<!--.*?-->', '', chunk, flags=re.S)
    if re.search(r'<(img|iframe|figure|table|form|svg|video|audio|ins|a)\b', text, re.I):
        return True
    return bool(re.sub(r'<[^>]+>|&nbsp;|\s', '', text))


def cardify(html):
    html = str(html or '')
    starts = [pos for tag, pos in top_level_blocks(html) if tag == 'h2']
    if not starts:
        return mark_safe(f'<section class="pcard">{html}</section>' if _has_content(html) else html)
    parts = [html[:starts[0]]] + [html[a:b] for a, b in zip(starts, starts[1:] + [len(html)])]
    out = []
    for i, chunk in enumerate(parts):
        if not _has_content(chunk):
            out.append(chunk)
            continue
        cls = 'pcard pcard-intro' if i == 0 else 'pcard'
        out.append(f'<section class="{cls}">{chunk}</section>')
    return mark_safe(''.join(out))
