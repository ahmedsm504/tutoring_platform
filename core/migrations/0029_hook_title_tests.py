"""تجارب عناوين بصيغة جذابة (رقم/فرق/أمثلة) لصفحات ترتيبها 6-8 في جوجل ونسبة النقر عليها أقل من 1%.

المحسّن التلقائي مابيجرّبش الصفحات اللي عنوانها فيه كلمة البحث أصلًا، فبنسجّل التجارب دي بنفس
نظامه: بتتقاس بعد 15 يوم وبترجع للعنوان القديم أوتوماتيك لو ماتحسنتش. بتتخطى أي صفحة مفيش لها
أرقام في Search Console (قاعدة بيانات جديدة) عشان مفيش أساس للمقارنة."""
from django.db import migrations
from django.utils import timezone

TESTS = [
    ('madd-types-tajweed', 'أنواع المدود مع أمثلة', 'أنواع المدود مع أمثلة: 10 أنواع وعدد حركات كل مد'),
    ('istila-and-istifal-letters', 'حروف الاستعلاء والاستفال', 'حروف الاستعلاء والاستفال: «خص ضغط قظ» مع الأمثلة'),
    ('madd-al-badal', 'مد البدل', 'مد البدل: تعريفه ومقداره وأمثلته (ءامنوا، إيمانا)'),
    ('qalqalah-rules', 'القلقلة في التجويد', 'القلقلة في التجويد: حروفها «قطب جد» ومراتبها بالأمثلة'),
    ('idgham-mutajanisayn', 'إدغام المتجانسين', 'إدغام المتجانسين: تعريفه وحروفه وأمثلته عند حفص'),
    ('idgham-with-and-without-ghunnah', 'الإدغام بغنة وبغير غنة', 'الإدغام بغنة وبغير غنة: الفرق والحروف بالأمثلة'),
    ('al-muawwidhat-meaning-and-virtues', 'المعوذتين', 'المعوذتين: ما هما؟ الفرق بينهما وبين المعوذات وفضلهما'),
    ('rawm-ishmam-waqf-guide', 'الروم والإشمام', 'الروم والإشمام في الوقف: الفرق والمواضع بالأمثلة'),
]


def start(apps, schema_editor):
    from urllib.parse import quote
    Post = apps.get_model('blog', 'Post')
    Perf = apps.get_model('core', 'GscPagePerformance')
    Test = apps.get_model('core', 'SerpTitleTest')
    now = timezone.now()
    for slug, query, title in TESTS:
        post = Post.objects.filter(slug=slug, status='published').first()
        if not post or post.serp_title or Test.objects.filter(post=post).exists():
            continue
        perf = (Perf.objects.filter(url__endswith=f'/blog/{slug}/').first()
                or Perf.objects.filter(url__endswith=f'/blog/{quote(slug)}/').first())
        if not perf or perf.impressions < 100:
            continue
        Test.objects.create(post=post, query=query, old_title=post.title, new_title=title,
                            base_impressions=perf.impressions, base_ctr=perf.ctr,
                            base_position=perf.position, started_at=now)
        post.serp_title = title
        post.save(update_fields=['serp_title'])


class Migration(migrations.Migration):
    dependencies = [('core', '0028_student_portal_language'), ('blog', '0182_link_worthy_english_articles')]
    operations = [migrations.RunPython(start, migrations.RunPython.noop)]
