"""وسوم للسرعة: إدراج CSS صغير جوه الصفحة بدل طلب منفصل يعطّل الرسم."""
import re
from functools import lru_cache

from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.utils.safestring import mark_safe

register = template.Library()


@lru_cache(maxsize=8)
def _inline(path):
    found = finders.find(path)
    if not found:
        return None
    with open(found, encoding='utf-8') as f:
        css = f.read()
    base = path.rsplit('/', 1)[0]

    def fix(m):
        # url('../fonts/x.woff2') → الرابط النهائي بالـ hash من الـ static storage
        rel = m.group(2)
        parts = (base + '/' + rel).split('/')
        out = []
        for p in parts:
            if p == '..':
                out.pop()
            elif p and p != '.':
                out.append(p)
        return f"url('{static('/'.join(out))}')"
    css = re.sub(r"url\((['\"]?)(?!data:|https?:|/)([^'\")]+)\1\)", fix, css)
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    return re.sub(r'\s*\n\s*', '', css).strip()


@register.simple_tag
def inline_css(path):
    """<style> بمحتوى ملف CSS صغير (الخطوط مثلًا)، ولو الملف مش موجود نرجع <link> عادي"""
    css = _inline(path)
    if css is None:
        return mark_safe(f'<link rel="stylesheet" href="{static(path)}">')
    return mark_safe(f'<style>{css}</style>')
