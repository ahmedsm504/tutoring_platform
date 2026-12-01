"""شيل أسعار الساعة من صفحات التوظيف (المعلمات والمشرفات): الأسعار ممكن تتغير في أي وقت، أو النظام ميبقاش بالساعة أصلًا.
بيعدّل النصوص اللي في قاعدة البيانات بس في الأماكن اللي فيها سعر، ومن غير ما يلمس أي حاجة تانية الإدارة كتبتها."""
import re

from django.db import migrations

PAY = re.compile(r'جنيه|سعر الساعة|الراتب')
FAQ_PAY = 'ما المقابل المادي؟ | نوضّح المقابل المادي ونظام المحاسبة بالتفصيل في المقابلة.'
# النصوص الأصلية اللي اتكتبت بيها الوظايف، ببديل مكتوب كويس. أي نص اتعدّل من لوحة التحكم بيتشال منه جزء السعر بس.
EXACT = {
    'تعليم القرآن والتجويد للأطفال والكبار أونلاين من البيت. 50 جنيهًا للساعة قابلة للزيادة، وعقد سنة.':
        'تعليم القرآن والتجويد للأطفال والكبار أونلاين من البيت، بعقد عمل لمدة سنة قابل للتجديد.',
    'وظيفة معلمة قرآن وتجويد أونلاين من المنزل: 50 جنيهًا للساعة قابلة للزيادة، عقد سنة، من 1 ظهرًا لـ 8 مساءً. قدّمي الآن في 5 خطوات.':
        'وظيفة معلمة قرآن وتجويد أونلاين من المنزل للأطفال والكبار: عقد سنة، من 1 ظهرًا لـ 8 مساءً. قدّمي الآن في 5 خطوات.',
}


def drop_clauses(text):
    """بيشيل الجملة (لحد الفاصلة أو النقطة) اللي فيها سعر، والباقي زي ما هو"""
    if not text or not PAY.search(text):
        return text
    text = EXACT.get(text.strip(), text)
    if not PAY.search(text):
        return text
    parts = re.split(r'([،.])', text)
    out = []
    for i in range(0, len(parts), 2):
        clause, sep = parts[i], parts[i + 1] if i + 1 < len(parts) else ''
        if PAY.search(clause):
            if not sep and out and out[-1] in ('،', '.'):
                out[-1] = '.'  # آخر جملة اتشالت: الجملة اللي قبلها تخلص بنقطة
            continue
        out += [clause, sep] if sep else [clause]
    return re.sub(r'\s{2,}', ' ', ''.join(out)).strip()


def drop_lines(text):
    return '\n'.join(ln for ln in (text or '').split('\n') if not PAY.search(ln))


def fix_faq(text):
    lines = (text or '').split('\n')
    pos = next((i for i, ln in enumerate(lines) if PAY.search(ln)), None)
    if pos is None:
        return text
    rest = [ln for ln in lines if not PAY.search(ln)]
    # أول سؤال بيظهر مفتوح في الصفحة، فميبقاش هو سؤال الفلوس
    rest.insert(max(pos, 1) if rest else 0, FAQ_PAY)
    return '\n'.join(rest)


def run(apps, schema_editor):
    Job = apps.get_model('careers', 'JobOpening')
    Question = apps.get_model('careers', 'FormQuestion')
    for job in Job.objects.all():
        job.salary_value = job.salary_max = None
        if PAY.search(job.important_note or ''):
            job.important_note = ''
        for f in ('card_text', 'meta_description', 'meta_title', 'subtitle', 'intro', 'thanks_text'):
            setattr(job, f, drop_clauses(getattr(job, f)))
        for f in ('features', 'summary', 'requirements', 'process'):
            setattr(job, f, drop_lines(getattr(job, f)))
        job.faq = fix_faq(job.faq)
        job.save()
    for q in Question.objects.all():
        changed = False
        for f in ('policy_text', 'intro', 'help_text', 'label'):
            old = getattr(q, f) or ''
            new = drop_clauses(old)
            if new != old:
                setattr(q, f, new)
                changed = True
        if changed:
            q.save()


class Migration(migrations.Migration):
    dependencies = [('careers', '0005_pending_upload')]
    operations = [migrations.RunPython(run, migrations.RunPython.noop)]
