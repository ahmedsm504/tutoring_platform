"""فهرسة صفحات الأسئلة الفردية.

الإجابات القصيرة (أقل من MIN_WORDS كلمة) بتفضل noindex وبتتفهرس جوه صفحات التجميع (qna/hubs.py)،
عشان جوجل وأدسنس ميشوفوش مئات الصفحات الرفيعة. أول ما الإجابة تتوسع (content_seed/answers/<slug>.md)
وتعدّي الحد، الصفحة بتتفتح لجوجل وتدخل خريطة الموقع لوحدها.
"""
import re

MIN_WORDS = 300

_TAG = re.compile(r'<[^>]+>')
_MD = re.compile(r'[*_#>|`\-]+')


def answer_words(text):
    return len(re.findall(r'\S+', _MD.sub(' ', _TAG.sub(' ', text or ''))))


def is_indexable(question):
    if getattr(question, 'status', 'approved') != 'approved':
        return False
    try:
        answer = question.official_answer
    except Exception:
        return False
    return bool(answer) and answer_words(answer.answer_text) >= MIN_WORDS
