from django.contrib import admin
from django.utils.html import format_html
from .models import Group, Student, Subject, Session, AttendanceRecord


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display  = ['name', 'student_count', 'created_at']
    search_fields = ['name']

    def student_count(self, obj):
        return obj.students.filter(is_active=True).count()
    student_count.short_description = "Talabalar soni"


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display   = ['student_id', 'full_name', 'group', 'phone', 'is_active']
    list_filter    = ['group', 'is_active']
    search_fields  = ['full_name', 'student_id']
    list_editable  = ['is_active']


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display  = ['name', 'teacher', 'schedule']
    search_fields = ['name', 'teacher']


class AttendanceRecordInline(admin.TabularInline):
    model  = AttendanceRecord
    extra  = 0
    fields = ['student', 'status', 'distance_m', 'checked_at']
    readonly_fields = ['distance_m', 'checked_at']


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display   = ['subject', 'group', 'date', 'status_badge',
                      'present_count', 'late_count', 'absent_count']
    list_filter    = ['status', 'group', 'date']
    search_fields  = ['subject__name', 'group__name']
    inlines        = [AttendanceRecordInline]
    readonly_fields = ['created_at']

    def status_badge(self, obj):
        colors = {'pending': '#f59e0b', 'active': '#22c55e', 'finished': '#3b82f6'}
        labels = {'pending': 'Kutilmoqda', 'active': '🟢 Faol', 'finished': '✅ Yakunlangan'}
        color  = colors.get(obj.status, '#999')
        label  = labels.get(obj.status, obj.status)
        return format_html(
            '<span style="color:{}; font-weight:bold">{}</span>', color, label
        )
    status_badge.short_description = "Holat"

    def present_count(self, obj):
        return format_html(
            '<span style="color:#22c55e; font-weight:bold">✅ {}</span>',
            obj.attendance_records.filter(status='present').count()
        )
    present_count.short_description = "Kelgan"

    def late_count(self, obj):
        return format_html(
            '<span style="color:#f59e0b; font-weight:bold">⚠️ {}</span>',
            obj.attendance_records.filter(status='late').count()
        )
    late_count.short_description = "Kech"

    def absent_count(self, obj):
        return format_html(
            '<span style="color:#ef4444; font-weight:bold">❌ {}</span>',
            obj.attendance_records.filter(status='absent').count()
        )
    absent_count.short_description = "Kelmagan"


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display  = ['student', 'session', 'status_badge', 'distance_m', 'checked_at']
    list_filter   = ['status', 'session__group']
    search_fields = ['student__full_name', 'student__student_id']
    readonly_fields = ['distance_m', 'checked_at']

    def status_badge(self, obj):
        colors = {'present': '#22c55e', 'late': '#f59e0b',
                  'absent': '#ef4444', 'pending': '#94a3b8'}
        return format_html(
            '<b style="color:{}">{}</b>',
            colors.get(obj.status, '#999'),
            obj.get_status_display()
        )
    status_badge.short_description = "Holat"


admin.site.site_header = "🎓 GPS Davomad Tizimi"
admin.site.site_title  = "Attendance Admin"
admin.site.index_title = "Saidov Abbosxon — Boshqaruv paneli"
