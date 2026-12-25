from django.contrib import admin
from .models import Report, ScheduledReport


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['report_type', 'period', 'start_date', 'end_date', 'status', 'branch', 'created_at']
    list_filter = ['report_type', 'period', 'status', 'branch']
    search_fields = ['report_type']
    readonly_fields = ['created_at', 'completed_at']


@admin.register(ScheduledReport)
class ScheduledReportAdmin(admin.ModelAdmin):
    list_display = ['name', 'report_type', 'period', 'is_active', 'last_run', 'next_run']
    list_filter = ['report_type', 'period', 'is_active']
    search_fields = ['name']
