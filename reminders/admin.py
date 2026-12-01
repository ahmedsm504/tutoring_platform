from django.contrib import admin

from .models import Reminder


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ('kind', 'hour', 'progress', 'active', 'last_sent', 'sent_count', 'expires', 'created_at')
    list_filter = ('kind', 'active')
    readonly_fields = ('token', 'kind', 'hour', 'tz_offset', 'progress', 'expires', 'last_sent', 'sent_count', 'created_at')
