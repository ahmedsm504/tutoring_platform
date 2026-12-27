from django.contrib import admin
from .models import (
    Country, Teacher, Student, StudentNote, Expense, Payment, TeacherSalaryRecord, MonthlyEvaluation,
    Lesson, ScheduleRequest, TeacherComplaint, Supervisor, CurriculumDocument, TeacherActivity,
)


@admin.register(Supervisor)
class SupervisorAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'teachers_count', 'is_active')
    search_fields = ('name', 'phone')
    list_editable = ('is_active',)


@admin.register(CurriculumDocument)
class CurriculumDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_quran', 'order', 'is_active', 'uploaded_at')
    list_editable = ('order', 'is_active')
    list_filter = ('is_quran', 'is_active')


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'flag_icon', 'is_active')
    list_editable = ('is_active',)


class SalaryRecordInline(admin.TabularInline):
    model = TeacherSalaryRecord
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'supervisor', 'governorate', 'lesson_rate', 'calculated_salary', 'current_students_count', 'previous_students_count')
    list_filter = ('supervisor',)
    search_fields = ('name', 'phone')
    inlines = [SalaryRecordInline]


class StudentNoteInline(admin.TabularInline):
    model = StudentNote
    extra = 1
    readonly_fields = ('created_at',)


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 1


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'teacher', 'month', 'status', 'payment_status', 'enrollment_type', 'acquisition_source')
    list_filter = ('country', 'status', 'payment_status', 'teacher', 'enrollment_type', 'acquisition_source')
    search_fields = ('name', 'phone')
    inlines = [StudentNoteInline, PaymentInline]


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('student', 'amount', 'date', 'note')
    list_filter = ('date',)
    search_fields = ('student__name',)


@admin.register(TeacherSalaryRecord)
class TeacherSalaryRecordAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'payout_date', 'base_amount', 'bonus', 'deduction', 'leave_days', 'net_amount')
    list_filter = ('payout_date', 'teacher')
    search_fields = ('teacher__name',)


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'amount', 'date')
    list_filter = ('category', 'date')
    search_fields = ('title',)


@admin.register(MonthlyEvaluation)
class MonthlyEvaluationAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'month_label', 'teacher_name', 'template', 'created_at')
    list_filter = ('template', 'month_label')
    search_fields = ('student_name', 'teacher_name')
    readonly_fields = ('public_token', 'created_at')


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('student', 'teacher', 'scheduled_at', 'status', 'recorded_by', 'status_recorded_at', 'created_by', 'was_late')
    list_filter = ('status', 'teacher', 'was_late', 'recorded_by', 'created_by')
    search_fields = ('student__name', 'teacher__name')
    readonly_fields = ('created_at',)


@admin.register(ScheduleRequest)
class ScheduleRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'teacher', 'request_type', 'status', 'created_at', 'reviewed_at')
    list_filter = ('status', 'request_type', 'teacher')
    search_fields = ('student__name', 'teacher__name')
    readonly_fields = ('created_at', 'reviewed_at')


@admin.register(TeacherComplaint)
class TeacherComplaintAdmin(admin.ModelAdmin):
    list_display = ('teacher', 'date', 'description')
    list_filter = ('teacher', 'date')
    search_fields = ('teacher__name', 'description')


@admin.register(TeacherActivity)
class TeacherActivityAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'teacher', 'kind', 'student_name', 'status', 'lesson_at', 'delay_minutes')
    list_filter = ('kind', 'status', 'teacher')
    search_fields = ('teacher__name', 'student_name')
    readonly_fields = ('created_at',)


from .models import GscUrlStatus  # noqa: E402


class GscIndexedFilter(admin.SimpleListFilter):
    title = 'متفهرسة؟'
    parameter_name = 'indexed'

    def lookups(self, request, model_admin):
        return (('yes', 'متفهرسة'), ('no', 'مش متفهرسة'), ('problem', 'فيها مشكلة من ناحية الموقع'))

    def queryset(self, request, qs):
        if self.value() == 'yes':
            return qs.filter(verdict='PASS')
        if self.value() == 'no':
            return qs.exclude(verdict='PASS')
        if self.value() == 'problem':
            return qs.exclude(problem='')
        return qs


@admin.register(GscUrlStatus)
class GscUrlStatusAdmin(admin.ModelAdmin):
    list_display = ('url', 'verdict', 'coverage_state', 'problem', 'last_crawl', 'checked_at')
    list_filter = (GscIndexedFilter, 'coverage_state', 'verdict')
    search_fields = ('url', 'coverage_state', 'problem')
    readonly_fields = [f.name for f in GscUrlStatus._meta.fields]
    date_hierarchy = 'checked_at'


from .models import GscPagePerformance  # noqa: E402


class PageStatusFilter(admin.SimpleListFilter):
    """افتراضيًا: الصفحات الشغالة بس (الفرص الحقيقية)، والباقي بالاختيار"""
    title = 'حالة الصفحة دلوقتي'
    parameter_name = 'st'

    def lookups(self, request, model_admin):
        return [('live', 'شغالة ومفتوحة لجوجل (الافتراضي)'), ('redirect', 'بتحوّل لصفحة تانية'),
                ('noindex', 'مقفولة على جوجل'), ('missing', 'مش موجودة'), ('all', 'الكل')]

    def choices(self, changelist):
        current = self.value() or 'live'
        for value, label in self.lookup_choices:
            yield {'selected': current == value, 'display': label,
                   'query_string': changelist.get_query_string({self.parameter_name: value})}

    def queryset(self, request, queryset):
        v = self.value() or 'live'
        if v == 'all':
            return queryset
        if v == 'live':  # الصفحات اللي حالتها لسه ماتحسبتش تتحسب شغالة
            return queryset.filter(page_status__in=['live', ''])
        return queryset.filter(page_status=v)


@admin.register(GscPagePerformance)
class GscPagePerformanceAdmin(admin.ModelAdmin):
    """الصفحات اللي بتظهر في جوجل ومحدش بيدوس عليها: أول الجدول = أكبر فرصة.
    الروابط بالعربي، وحالة كل صفحة دلوقتي، والفرق عن لقطة من 3-4 أسابيع (قبل/بعد التعديلات)."""
    list_display = ('page_link', 'status_badge', 'impressions', 'impr_change', 'clicks', 'clicks_change', 'ctr',
                    'position', 'position_change', 'opportunity', 'bookings', 'short_queries', 'actions_col')
    list_filter = (PageStatusFilter,)
    search_fields = ('url', 'top_queries')
    readonly_fields = [f.name for f in GscPagePerformance._meta.fields]
    list_per_page = 100

    def get_queryset(self, request):
        from datetime import timedelta
        from django.db.models import OuterRef, Subquery
        from django.utils import timezone
        from .models import GscPageSnapshot
        cutoff = timezone.localdate() - timedelta(days=21)
        base = GscPageSnapshot.objects.filter(url=OuterRef('url'), week__lte=cutoff).order_by('-week')
        return super().get_queryset(request).annotate(
            base_week=Subquery(base.values('week')[:1]), base_impr=Subquery(base.values('impressions')[:1]),
            base_clicks=Subquery(base.values('clicks')[:1]), base_pos=Subquery(base.values('position')[:1]))

    def changelist_view(self, request, extra_context=None):
        from django.contrib import messages
        from django.utils.safestring import mark_safe
        from .models import GscPageSnapshot
        if GscPagePerformance.objects.filter(page_status='').exists():
            from core.gsc_status import refresh_statuses
            refresh_statuses()
        first = GscPageSnapshot.objects.order_by('week').values_list('week', flat=True).first()
        messages.info(request, mark_safe(
            '📈 النسخة المرتبة بالفرص مع العنوان الحالي وزرار نسخ التقرير: '
            '<a href="/admin/seo-opportunities/">فرص الصفحة الأولى في جوجل</a>'
            '<br>الجدول بيعرض الصفحات الشغالة بس افتراضيًا (غيّرها من «حالة الصفحة» على الجنب). '
            'أعمدة «±» = الفرق عن لقطة من 3-4 أسابيع'
            + (f' (أول لقطة: {first}، فالفروق هتبان من بعد 3 أسابيع منها)' if first else ' (هتبان بعد أول لقطة)')
            + '. «حجوزات» = عدد اللي حجزوا تجربة ودخلوا الموقع من الصفحة دي أو كانت آخر صفحة قبل الحجز'
            ' (تسجيل مصدر الحجز بدأ 26/11/2026). الأرقام أقل شوية من Search Console لإن جوجل بيخبّي كلمات البحث النادرة.'))
        return super().changelist_view(request, extra_context)

    @admin.display(description='الصفحة', ordering='url')
    def page_link(self, obj):
        from urllib.parse import unquote, urlparse
        from django.utils.html import format_html
        path = unquote(urlparse(obj.url).path)
        return format_html('<a href="{}" target="_blank" rel="noopener" style="direction:ltr;unicode-bidi:plaintext">{}</a>',
                           obj.url, path[:90])

    @admin.display(description='الحالة', ordering='page_status')
    def status_badge(self, obj):
        from django.utils.html import format_html
        colors = {'live': '#1a7f37', 'redirect': '#9a6700', 'noindex': '#b3261e', 'missing': '#666'}
        return format_html('<span style="color:{};font-weight:600">{}</span>', colors.get(obj.page_status, '#666'),
                           obj.get_page_status_display() or '—')

    @staticmethod
    def _delta(now, before, better_if_lower=False, fmt='{:+d}'):
        from django.utils.html import format_html
        if before is None:
            return '—'
        d = round(now - before, 1) if isinstance(now, float) or isinstance(before, float) else now - before
        if not d:
            return '0'
        good = (d < 0) if better_if_lower else (d > 0)
        return format_html('<span style="color:{}">{}</span>', '#1a7f37' if good else '#b3261e', fmt.format(d))

    @admin.display(description='± ظهور')
    def impr_change(self, obj):
        return self._delta(obj.impressions, obj.base_impr)

    @admin.display(description='± نقرات')
    def clicks_change(self, obj):
        return self._delta(obj.clicks, obj.base_clicks)

    @admin.display(description='± ترتيب')
    def position_change(self, obj):
        return self._delta(obj.position, obj.base_pos, better_if_lower=True, fmt='{:+.1f}')

    @admin.display(description='حجوزات (90 يوم)')
    def bookings(self, obj):
        from urllib.parse import unquote, urlparse
        from django.utils.html import format_html
        from core.gsc_status import bookings_by_path
        n = bookings_by_path().get(unquote(urlparse(obj.url).path), 0)
        return format_html('<strong style="color:#1a7f37">{}</strong>', n) if n else '—'

    @admin.display(description='أهم كلمات البحث')
    def short_queries(self, obj):
        return obj.top_queries[:120]

    @admin.display(description='')
    def actions_col(self, obj):
        import re
        from urllib.parse import unquote, urlparse
        from django.urls import reverse
        from django.utils.html import format_html
        from blog.models import Post
        m = re.match(r'^/blog/([^/]+)/$', unquote(urlparse(obj.url).path))
        post = Post.objects.filter(slug=m.group(1)).only('id').first() if m else None
        if not post:
            return ''
        return format_html('<a href="{}">✏️ تعديل</a>', reverse('admin:blog_post_change', args=[post.pk]))

    def has_add_permission(self, request):
        return False


from .models import SerpOverride, SerpTitleTest  # noqa: E402


@admin.register(SerpTitleTest)
class SerpTitleTestAdmin(admin.ModelAdmin):
    """تجارب العناوين والأوصاف اللي محسّن نسبة النقر عملها لوحده، ونتيجة كل واحدة بعد 15 يوم"""
    list_display = ('new_title', 'path', 'source', 'query', 'status', 'base_ctr', 'result_ctr', 'base_position',
                    'result_position', 'started_at')
    list_filter = ('status', 'source')
    search_fields = ('new_title', 'old_title', 'new_description', 'query', 'path')
    raw_id_fields = ('post',)


@admin.register(SerpOverride)
class SerpOverrideAdmin(admin.ModelAdmin):
    """العنوان والوصف اللي بيظهروا في جوجل بدل عنوان ووصف القالب. امسح الصف يرجع القالب الأصلي."""
    list_display = ('path', 'title', 'description', 'updated_at')
    search_fields = ('path', 'title', 'description')
