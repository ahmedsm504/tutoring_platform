"""أدوات قوالب بوابة الطالب"""
from django import template

register = template.Library()


@register.simple_tag
def latin_surah_names():
    """أسماء السور بحروف لاتيني (لمشغّل القرآن والألعاب في بوابة الطالب الإنجليزي/الفرنساوي)"""
    from core.en_content import SURAH_EN
    return [name for name, _ in SURAH_EN]
