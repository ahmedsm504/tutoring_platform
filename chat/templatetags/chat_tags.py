from django import template
from django.utils.translation import gettext

register = template.Library()


@register.simple_tag
def sender_label(m, role):
    if m.sender_type == 'admin':
        return '🏢 ' + gettext('الإدارة')
    if m.sender_type == role:
        return gettext('أنت') if role == 'student' else 'أنتِ'
    if m.sender_type == 'teacher':
        return f"👩‍🏫 {m.teacher.name}" if m.teacher_id else '👩‍🏫 ' + gettext('المعلمة')
    return f"🎓 {m.conversation.student.name}"


@register.filter
def is_mine(m, role):
    return m.sender_type == role
