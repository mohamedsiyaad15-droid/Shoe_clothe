from django.contrib import admin
from .models import (CompanySettings, TaxRate, InvoiceTemplate, ReceiptTemplate,
                     EmailSettings, SMSSettings, BackupLog)


@admin.register(CompanySettings)
class CompanySettingsAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'currency', 'updated_at']


@admin.register(TaxRate)
class TaxRateAdmin(admin.ModelAdmin):
    list_display = ['name', 'rate', 'is_default', 'is_active']
    list_filter = ['is_default', 'is_active']


@admin.register(InvoiceTemplate)
class InvoiceTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_default', 'updated_at']


@admin.register(ReceiptTemplate)
class ReceiptTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_default', 'paper_width']


@admin.register(EmailSettings)
class EmailSettingsAdmin(admin.ModelAdmin):
    list_display = ['smtp_host', 'from_email', 'enabled']


@admin.register(SMSSettings)
class SMSSettingsAdmin(admin.ModelAdmin):
    list_display = ['provider', 'sender_id', 'enabled']


@admin.register(BackupLog)
class BackupLogAdmin(admin.ModelAdmin):
    list_display = ['backup_type', 'file_name', 'status', 'created_at']
    list_filter = ['backup_type', 'status']
