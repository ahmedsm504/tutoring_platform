from django.contrib import admin

from .models import Homework, StudentActivity, Submission, TafsirVersion


class SubmissionInline(admin.TabularInline):
    model = Submission
    extra = 0
    readonly_fields = ('submitted_at', 'reviewed_at')


@admin.register(Homework)
class HomeworkAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'teacher', 'kind', 'due_date', 'created_at')
    list_filter = ('kind', 'teacher')
    search_fields = ('title', 'student__name', 'teacher__name', 'instructions')
    inlines = [SubmissionInline]


@admin.register(StudentActivity)
class StudentActivityAdmin(admin.ModelAdmin):
    list_display = ('student', 'kind', 'detail', 'points', 'created_at')
    list_filter = ('kind',)
    search_fields = ('student__name',)


@admin.register(TafsirVersion)
class TafsirVersionAdmin(admin.ModelAdmin):
    """للتأكد إن التفسير اتحمّل من QuranEnc (العدد لازم 6236) ورقم الإصدار"""
    list_display = ('source', 'version', 'count', 'method', 'synced_at', 'attempted_at', 'short_error')
    readonly_fields = ('source', 'title', 'version', 'last_update', 'count', 'method', 'synced_at', 'attempted_at',
                       'last_error')

    @admin.display(description='آخر خطأ')
    def short_error(self, obj):
        return (obj.last_error or '—')[:160]
