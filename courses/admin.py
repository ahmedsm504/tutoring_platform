from django.contrib import admin

from .models import CourseCertificate


@admin.register(CourseCertificate)
class CourseCertificateAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'country', 'score', 'contact_ok', 'contacted', 'created_at')
    list_filter = ('course', 'contact_ok', 'contacted', 'created_at')
    list_editable = ('contacted',)
    search_fields = ('name', 'phone', 'email', 'code', 'country')
    readonly_fields = ('code', 'course', 'score', 'created_at')
    fields = ('code', 'course', 'name', 'gender', 'phone', 'country', 'email', 'score', 'contact_ok', 'contacted', 'notes', 'created_at')
