import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import Competition, Entry, Participant


@admin.register(Competition)
class CompetitionAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_date', 'days', 'registration_open')
    fields = ('title', 'slug', 'start_date', 'days', 'registration_open', 'prizes')


class EntryInline(admin.TabularInline):
    model = Entry
    extra = 0
    can_delete = False
    readonly_fields = ('day', 'reading', 'quiz_right', 'tasmee', 'points', 'created_at')


@admin.action(description='تصدير المختارين CSV')
def export_csv(modeladmin, request, queryset):
    resp = HttpResponse(content_type='text/csv; charset=utf-8')
    resp['Content-Disposition'] = 'attachment; filename="ramadan-participants.csv"'
    resp.write('﻿')
    w = csv.writer(resp)
    w.writerow(['الاسم', 'واتساب', 'الدولة', 'الفئة', 'النقاط', 'أيام المشاركة', 'موافق نكلمه', 'اتكلمنا معاه', 'التسجيل'])
    for p in queryset:
        w.writerow([p.name, p.phone, p.country, p.get_age_group_display(), p.points, p.days_active,
                    'نعم' if p.contact_ok else 'لا', 'نعم' if p.contacted else 'لا', p.created_at.strftime('%Y-%m-%d')])
    return resp


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'country', 'age_group', 'points', 'days_active', 'contact_ok', 'contacted', 'created_at')
    list_filter = ('competition', 'age_group', 'contact_ok', 'contacted')
    list_editable = ('contacted',)
    search_fields = ('name', 'phone', 'country')
    readonly_fields = ('points', 'days_active', 'created_at', 'personal_link')
    fields = ('competition', 'name', 'gender', 'age_group', 'country', 'phone', 'contact_ok', 'contacted',
              'points', 'days_active', 'created_at', 'personal_link')
    inlines = [EntryInline]
    actions = [export_csv]

    @admin.display(description='رابط صفحة المتسابق (ابعته له لو ضاع منه)')
    def personal_link(self, obj):
        return f'https://alagme.com/ramadan/competition/p/{obj.token}/' if obj.pk else ''
