# sitemaps.py (النسخة النهائية بعد التعديل ومعالجة خطأ None)
from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from django.urls import NoReverseMatch


def _reversible(objs, name):
    """بنشيل أي عنصر الـ slug بتاعه مايعملش رابط (مقال قديم مثلًا) بدل ما الخريطة كلها تقع بـ 500"""
    out = []
    for o in objs:
        try:
            reverse(name, args=[o.slug])
        except NoReverseMatch:
            continue
        out.append(o)
    return out

# استيراد الموديلات مع التأكد من وجود التطبيقات
try:
    from blog.models import Post, Category
    HAS_BLOG = True
except ImportError:
    HAS_BLOG = False

try:
    from accounts.models import TrialBooking
    HAS_ACCOUNTS = True
except ImportError:
    HAS_ACCOUNTS = False

try:
    from qna.models import PublicQuestion, QuestionCategory, QuestionAnswer
    HAS_QNA = True
except ImportError:
    HAS_QNA = False


class StaticViewSitemap(Sitemap):
    """الصفحات الثابتة المهمة بس (صفحات الدخول والتسجيل وفورم السؤال اتشالوا: مالهمش قيمة في البحث
    وكانوا متعارضين مع robots.txt)"""
    protocol = 'https'

    PAGES = [
        ('home', 1.0, 'daily'),
        ('pricing', 0.9, 'weekly'),
        ('tajweed_charts', 0.8, 'monthly'),
        ('countries', 0.7, 'monthly'),
        ('level_test', 0.7, 'monthly'),
        ('ramadan', 0.8, 'weekly'),
        ('juz_amma_challenge', 0.7, 'monthly'),
        ('quran_tasmee', 0.8, 'monthly'),
        ('tajweed_course', 0.9, 'weekly'),
        ('courses_index', 0.9, 'weekly'),
        ('ramadan_competition', 0.8, 'weekly'),
        ('quran_kids', 0.8, 'weekly'),
        ('kids_corner', 0.8, 'weekly'),
        ('kids_surah_quiz', 0.8, 'weekly'),
        ('kids_adab', 0.7, 'monthly'),
        ('kids_adhkar', 0.8, 'monthly'),
        ('adhkar_index', 0.9, 'monthly'),
        ('adhkar_tasbeeh', 0.8, 'monthly'),
        ('quran_review', 0.8, 'monthly'),
        ('quran_juz_index', 0.9, 'monthly'),
        ('quran_tafsir_index', 0.9, 'monthly'),
        ('asma_allah', 0.9, 'monthly'),
        ('kids_nawawi', 0.8, 'monthly'),
        ('kids_games', 0.7, 'monthly'),
        ('kids_questions', 0.9, 'weekly'),
        ('kids_school', 0.6, 'monthly'),
        ('kids_questions_print', 0.7, 'monthly'),
        ('en_kids_questions', 0.8, 'weekly'),
        ('en_kids_questions_print', 0.6, 'monthly'),
        ('kids_worksheets', 0.8, 'monthly'),
        ('halaqa_schedule', 0.7, 'monthly'),
        ('free_tools', 0.8, 'weekly'),
        ('en_free_tools', 0.7, 'weekly'),
        ('fr_home', 0.7, 'weekly'),
        ('fr_pricing', 0.7, 'weekly'),
        ('fr_contact', 0.6, 'monthly'),
        ('fr_about', 0.5, 'monthly'),
        ('en_kids_corner', 0.7, 'weekly'),
        ('en_kids_adab', 0.6, 'monthly'),
        ('en_kids_adhkar', 0.7, 'monthly'),
        ('en_kids_games', 0.6, 'monthly'),
        ('weekly_quiz', 0.8, 'weekly'),
        ('en_weekly_quiz', 0.6, 'weekly'),
        ('quran_certificate', 0.6, 'monthly'),
        ('contact', 0.8, 'monthly'),
        ('about', 0.7, 'monthly'),
        ('quality_standards', 0.7, 'monthly'),
        ('editorial_policy', 0.4, 'yearly'),
        ('link_to_us', 0.5, 'monthly'),
        ('privacy', 0.3, 'yearly'),
        ('terms', 0.3, 'yearly'),
        ('blog_list', 0.8, 'daily'),
        ('site_index', 0.6, 'daily'),
        ('qna:question_list', 0.8, 'daily'),
        # النسخة الإنجليزية (/en/) للزوار من برا الدول العربية
        ('en_home', 0.9, 'weekly'),
        ('en_pricing', 0.8, 'monthly'),
        ('en_countries', 0.6, 'monthly'),
        ('en_contact', 0.7, 'monthly'),
        ('en_about', 0.6, 'monthly'),
        ('en_quality_standards', 0.6, 'monthly'),
        ('en_blog_list', 0.7, 'weekly'),
        ('en_quran_index', 0.7, 'monthly'),
        ('en_quran_kids', 0.7, 'weekly'),
        ('en_ramadan', 0.8, 'weekly'),
        ('en_juz_amma_challenge', 0.7, 'monthly'),
        ('en_quran_certificate', 0.6, 'monthly'),
        ('en_quran_tasmee', 0.7, 'monthly'),
        ('en_tajweed_course', 0.8, 'weekly'),
        ('en_editorial_policy', 0.3, 'yearly'),
        ('en_link_to_us', 0.5, 'monthly'),
        ('en_privacy', 0.3, 'yearly'),
        ('en_terms', 0.3, 'yearly'),
    ]

    def items(self):
        return self.PAGES

    def location(self, obj):
        return reverse(obj[0])

    def priority(self, obj):
        return obj[1]

    def changefreq(self, obj):
        return obj[2]

    def lastmod(self, obj):
        # آخر تحديث حقيقي للصفحات اللي محتواها بيتغير (بدل "دلوقتي" كل مرة - جوجل بيتجاهل ده)
        if obj[0] in ('blog_list', 'home', 'site_index', 'en_home', 'en_blog_list') and HAS_BLOG:
            p = Post.objects.filter(status='published').order_by('-published_at').values_list('published_at', flat=True).first()
            return p
        if obj[0] == 'qna:question_list' and HAS_QNA:
            return PublicQuestion.objects.filter(status='approved').order_by('-created_at').values_list('created_at', flat=True).first()
        return None


class CountrySitemap(Sitemap):
    """صفحات تحفيظ القرآن أونلاين لكل دولة (core/countries.py)"""
    protocol = 'https'
    priority = 0.8
    changefreq = 'monthly'

    def items(self):
        from core.countries import COUNTRIES, EN
        from core.program_pages import PAGES
        return ([('country_page', c['slug']) for c in COUNTRIES] + [('en_country_page', s) for s in EN]
                + [('program_page', s) for s in PAGES])

    def location(self, item):
        return reverse(item[0], args=[item[1]])


class CoursesSitemap(Sitemap):
    """صفحات الكورسات المجانية (/courses/<slug>/). الدروس نفسها مش هنا: صفحة الكورس هي اللي بتتفهرس"""
    protocol = 'https'
    priority = 0.9
    changefreq = 'weekly'

    def items(self):
        from courses.engine import CATALOG, CATALOG_EN, course
        out = [reverse('c_landing', args=[slug]) for slug in CATALOG]
        out += [reverse('en_c_landing', args=[slug]) for slug in CATALOG_EN]
        # دروس ليها عنوان سيو (زي أيام حفظ جزء عم) بتتفهرس هي كمان
        for slug in [*CATALOG, *CATALOG_EN]:
            out += [les['url'] for les in course(slug).lessons if les.get('seo')]
        return out

    def location(self, url):
        return url


class KidsExtrasSitemap(Sitemap):
    """صفحات الأطفال والمعلمين اللي بتتولد من بيانات: مواضيع بنك الأسئلة الدينية (وأوراق العمل)"""
    protocol = 'https'
    priority = 0.8
    changefreq = 'monthly'

    def items(self):
        from learning import qbank, worksheets
        from learning.qbank_en import TOPICS as EN
        return ([f'/kids/questions/{t["slug"]}/' for t in qbank.TOPICS] + [f'/en/kids/questions/{t["slug"]}/' for t in EN]
                + worksheets.urls())

    def location(self, url):
        return url


class WordGuideSitemap(Sitemap):
    protocol = 'https'

    def items(self):
        from blog.word_guides import library
        return [''] + [g.code for g in library()[0].values() if g.indexable]

    def location(self, code):
        return reverse('word_guide', args=[code]) if code else reverse('word_guides')


class BlogPostSitemap(Sitemap):
    """Sitemap موحد لجميع مقالات المدونة مع أولوية ديناميكية"""
    changefreq = "weekly"
    protocol = 'https'
    # كان 1000: وخريطة الموقع ملف واحد (/sitemap.xml) فأي مقال بعد الألف ماكانش بيظهر فيها خالص.
    # جوجل بيقبل لحد 50 ألف رابط في الملف الواحد.
    limit = 45000

    def items(self):
        """جلب جميع المقالات المنشورة"""
        if not HAS_BLOG:
            return []
        # المقالات الطويلة بس (المقالات القصيرة عليها noindex - انظر blog.models.INDEX_MIN_CHARS)
        return _reversible(Post.objects.indexable().exclude(slug='').exclude(slug__isnull=True)
                           .order_by('-published_at'), 'blog_detail')

    def lastmod(self, obj):
        """آخر تعديل للمقال"""
        return obj.updated_at if hasattr(obj, 'updated_at') else obj.published_at

    def location(self, obj):
        return reverse('blog_detail', args=[obj.slug])
    
    def priority(self, obj):
        """أولوية ديناميكية بناءً على عدة عوامل"""
        # أعلى أولوية للمقالات المميزة
        if hasattr(obj, 'is_featured') and obj.is_featured:
            return 0.95
        
        # أولوية عالية للمقالات الأكثر مشاهدة
        if hasattr(obj, 'views_count'):
            if obj.views_count > 500:
                return 0.9
            elif obj.views_count > 100:
                return 0.85
        
        # أولوية متوسطة للمقالات الحديثة (آخر 7 أيام) - مع التحقق من وجود تاريخ
        if obj.published_at and (timezone.now() - obj.published_at) < timedelta(days=7):
            return 0.8
        
        # أولوية افتراضية
        return 0.7


class BlogCategorySitemap(Sitemap):
    """Sitemap لتصنيفات المدونة"""
    changefreq = "weekly"
    priority = 0.7
    protocol = 'https'

    def items(self):
        if not HAS_BLOG:
            return []
        return Category.objects.filter(pk__in=Post.objects.indexable().values('category_id')).order_by('name')

    def lastmod(self, obj):
        if not HAS_BLOG:
            return timezone.now()
            
        latest_post = Post.objects.filter(
            category=obj, 
            status='published'
        ).order_by('-published_at').first()
        
        return latest_post.published_at if latest_post else timezone.now()

    def location(self, obj):
        return reverse('category_posts', args=[obj.slug])


class QNAQuestionsSitemap(Sitemap):
    """Sitemap موحد لجميع أسئلة QNA مع أولوية ديناميكية (يغطي جميع الحالات)"""
    changefreq = "daily"
    protocol = 'https'
    limit = 45000

    def items(self):
        if not HAS_QNA:
            return []
        from django.db.models import Exists, OuterRef
        return _reversible(PublicQuestion.objects.filter(status='approved', official_answer__isnull=False).exclude(slug='').exclude(slug__isnull=True)
                           .annotate(has_answer=Exists(QuestionAnswer.objects.filter(question=OuterRef('pk'))))
                           .order_by('-created_at'), 'qna:question_detail')

    def lastmod(self, obj):
        return obj.updated_at if hasattr(obj, 'updated_at') else obj.created_at

    def location(self, obj):
        return reverse('qna:question_detail', args=[obj.slug])
    
    def priority(self, obj):
        """أولوية ديناميكية تشمل جميع العوامل (مميز، متكرر، مُجاب، مشاهدات، حديث)"""
        # 1. الأسئلة المميزة (إذا كان لديك حقل is_featured)
        if hasattr(obj, 'is_featured') and obj.is_featured:
            return 0.95
        
        # 2. الأسئلة المتكررة (frequent)
        if hasattr(obj, 'is_frequent') and obj.is_frequent:
            return 0.9
        
        # 3. الأسئلة التي لها إجابة معتمدة (محسوبة مرة واحدة في items)
        if getattr(obj, 'has_answer', False):
            return 0.85

        # 4. الأسئلة الأكثر مشاهدة
        if hasattr(obj, 'view_count'):
            if obj.view_count > 500:
                return 0.88
            elif obj.view_count > 100:
                return 0.8
        
        # 5. الأسئلة الحديثة (آخر 48 ساعة) - مع التحقق من وجود تاريخ
        if obj.created_at and (timezone.now() - obj.created_at) < timedelta(days=2):
            return 0.82
        
        # 6. أولوية افتراضية
        return 0.7


class QNAIndexableQuestionsSitemap(Sitemap):
    """الأسئلة اللي إجابتها اتوسعت وبقت مفتوحة لجوجل (qna/indexing.py)"""
    changefreq = "monthly"
    priority = 0.7
    protocol = 'https'

    def items(self):
        if not HAS_QNA:
            return []
        from qna.views import question_redirects
        qs = (PublicQuestion.objects.filter(status='approved', official_answer__isnull=False)
              .exclude(slug='').exclude(slug__isnull=True).exclude(slug__in=list(question_redirects()))
              .select_related('official_answer').order_by('id'))
        return [q for q in qs if q.is_indexable]

    def lastmod(self, obj):
        return obj.official_answer.updated_at

    def location(self, obj):
        return reverse('qna:question_detail', args=[obj.slug])


class QNACategorySitemap(Sitemap):
    """صفحات الأسئلة الشائعة المجمعة لكل تصنيف (qna/hubs.py). دي اللي بتتفهرس بدل الأسئلة الفردية القصيرة."""
    changefreq = "weekly"
    priority = 0.75
    protocol = 'https'

    def items(self):
        if not HAS_QNA:
            return []
        from qna.hubs import hub_pages
        return hub_pages()

    def lastmod(self, obj):
        return obj[2]

    def location(self, obj):
        from qna.hubs import hub_url
        return hub_url(obj[0], obj[1])


# ملاحظة: تمت إزالة الخرائط التالية لتجنب التكرار:
# - QNAAnsweredQuestionsSitemap
# - FrequentQuestionsSitemap
# - NewsSitemap
# - PopularPagesSitemap
# لأن وظائفها مغطاة بالكامل في QNAQuestionsSitemap و BlogPostSitemap من خلال دوال priority الذكية.


class QuranSitemap(Sitemap):
    """صفحات المصحف: فهرس السور + صفحة لكل سورة (114) - بحث قوي جدًا زي "سورة الكهف مكتوبة" """
    protocol = 'https'
    changefreq = 'monthly'

    def items(self):
        from learning.surah_hifz_intro import INTRO
        # + صفحات «طريقة حفظ سورة X» (السور اللي من غير يوم في كورس حفظ؛ الباقي بيتحوّل لأيام الكورسات)
        return ['index', 'tracker', 'hifz-index'] + list(range(1, 115)) + [f'hifz-{n}' for n in sorted(INTRO)]

    def location(self, obj):
        if obj == 'tracker':
            return reverse('quran_tracker')
        if obj == 'hifz-index':
            return reverse('surah_hifz_index')
        if isinstance(obj, str) and obj.startswith('hifz-'):
            return reverse('quran_surah_hifz', args=[int(obj[5:])])
        return reverse('quran_index') if obj == 'index' else reverse('quran_surah', args=[obj])

    def priority(self, obj):
        if obj in ('index', 'hifz-index'):
            return 0.85
        if obj == 'tracker':
            return 0.7
        if isinstance(obj, str):
            return 0.7
        return 0.75 if obj in (1, 2, 18, 36, 55, 56, 67, 112, 113, 114) else 0.6


class AyahSitemap(Sitemap):
    """صفحة لكل آية (6236) بالتفسير الميسر: «تفسير الآية X من سورة Y»"""
    protocol = 'https'
    changefreq = 'yearly'

    def items(self):
        from learning.ayah import all_urls
        from learning.adhkar import SLUG_ORDER
        from learning.seo_focus import keep
        # صفحات الآيات اللي عمرها ما ظهرت في البحث برا السايت ماب (learning/seo_focus.py)
        return (['/quran/search/'] + [f'/adhkar/{s}/' for s in SLUG_ORDER] + [f'/kids/nawawi/{n}/' for n in range(1, 43)]
                + [f'/quran/{n}/tafsir/' for n in range(1, 115)] + [f'/quran/juz/{j}/' for j in range(1, 31)]
                + keep(all_urls()))

    def location(self, obj):
        return obj

    def priority(self, obj):
        from learning.ayah import NAMES
        if obj.startswith('/adhkar/'):
            return 0.9
        if obj.startswith('/kids/nawawi/'):
            return 0.7
        if obj.endswith('/tafsir/') or obj.startswith('/quran/juz/'):
            return 0.8
        if obj == '/quran/search/' or tuple(int(x) for x in obj.strip('/').split('/')[1:]) in NAMES:
            return 0.8
        return 0.5


class EnQuranSitemap(Sitemap):
    """صفحات القرآن الإنجليزي: السور بالترجمة، صفحة لكل آية، والأجزاء (/en/quran/...)"""
    protocol = 'https'
    changefreq = 'yearly'

    def items(self):
        from learning.seo_focus import keep
        from learning.views_en_quran import all_urls
        return keep(all_urls())

    def location(self, obj):
        return obj

    def priority(self, obj):
        if obj.startswith('/en/quran/topics/'):
            return 0.8
        return 0.5 if obj.count('/') == 5 and not obj.startswith('/en/quran/juz/') else 0.7


class MushafPagesSitemap(Sitemap):
    """صفحات المصحف الـ 604 (/quran/page/N/)"""
    protocol = 'https'
    changefreq = 'yearly'
    priority = 0.5

    def items(self):
        from learning.seo_focus import keep
        return ['/quran/page/'] + keep([f'/quran/page/{p}/' for p in range(1, 605)])

    def location(self, obj):
        return obj


class QuranTajweedSitemap(Sitemap):
    """«أحكام التجويد في سورة X» (/quran/N/tajweed/) والفهرس؛ السور اللي ليها مقال بنفس العنوان برا (noindex)"""
    protocol = 'https'
    changefreq = 'monthly'

    def items(self):
        from learning.tajweed import dedicated_articles
        skip = dedicated_articles()
        return ['/quran/tajweed/'] + [f'/quran/{n}/tajweed/' for n in range(1, 115) if n not in skip]

    def location(self, obj):
        return obj

    def priority(self, obj):
        return 0.8 if obj == '/quran/tajweed/' else 0.7


class QuranTopicsSitemap(Sitemap):
    """«آيات عن …» بالعربي (/quran/topics/)"""
    protocol = 'https'
    changefreq = 'monthly'
    priority = 0.8

    def items(self):
        from learning.topics import TOPICS
        return ['/quran/topics/'] + [f'/quran/topics/{t[0]}/' for t in TOPICS]

    def location(self, obj):
        return obj


class PlannerSitemap(Sitemap):
    """حاسبة ختم القرآن وخطة الحفظ (عربي + إنجليزي) والصفحات الجاهزة (رمضان، 30 يوم، سنة…)"""
    protocol = 'https'
    changefreq = 'monthly'

    def items(self):
        from learning.views_planner import all_urls
        return all_urls()

    def location(self, obj):
        return obj

    def priority(self, obj):
        if obj.rstrip('/').endswith(('khatma', 'hifz-plan', 'khatam-planner', 'memorization-planner', 'ramadan')):
            return 0.85
        return 0.7


class JobSitemap(Sitemap):
    """صفحة الوظائف وكل وظيفة مفتوحة (جوجل للوظائف)"""
    protocol = 'https'
    changefreq = 'weekly'
    priority = 0.7

    def items(self):
        from careers.models import JobOpening
        return ['__list__'] + list(JobOpening.objects.filter(is_active=True))

    def location(self, obj):
        from django.urls import reverse
        return reverse('careers:list') if obj == '__list__' else obj.get_absolute_url()

    def lastmod(self, obj):
        from django.db.models import Max
        from careers.models import JobOpening
        if obj == '__list__':  # صفحة كل الوظائف بتتغير مع أي وظيفة
            return JobOpening.objects.filter(is_active=True).aggregate(m=Max('updated_at'))['m']
        return obj.updated_at


class VideoSitemap(Sitemap):
    """صفحة لكل فيديو (عليها VideoObject) + صفحة الفيديوهات"""
    protocol = 'https'
    changefreq = 'weekly'

    def items(self):
        try:
            from videos.models import Video
        except ImportError:
            return []
        return ['index'] + list(Video.objects.filter(is_published=True).order_by('-published_at'))

    def location(self, obj):
        return reverse('video_list') if obj == 'index' else obj.get_absolute_url()

    def lastmod(self, obj):
        if obj == 'index':
            from videos.models import Video
            return Video.objects.filter(is_published=True).order_by('-updated_at').values_list('updated_at', flat=True).first()
        return obj.updated_at

    def priority(self, obj):
        return 0.8 if obj == 'index' else 0.7
