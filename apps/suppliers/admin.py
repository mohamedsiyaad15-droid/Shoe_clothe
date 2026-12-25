from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import (Supplier, SupplierContact, SupplierPerformance, SupplierDocument,
                    SupplierPayment, SupplierNote, SupplierAgreement)


class SupplierContactInline(admin.TabularInline):
    model = SupplierContact
    extra = 1


class SupplierNoteInline(admin.TabularInline):
    model = SupplierNote
    extra = 1


class SupplierResource(resources.ModelResource):
    class Meta:
        model = Supplier


@admin.register(Supplier)
class SupplierAdmin(ImportExportModelAdmin):
    resource_class = SupplierResource
    list_display = ['name', 'code', 'contact_person', 'email', 'phone', 'city', 
                   'current_balance', 'is_active', 'created_at']
    list_filter = ['is_active', 'country', 'created_at']
    search_fields = ['name', 'code', 'contact_person', 'email']
    inlines = [SupplierContactInline, SupplierNoteInline]
    readonly_fields = ['created_at', 'updated_at']


@admin.register(SupplierContact)
class SupplierContactAdmin(admin.ModelAdmin):
    list_display = ['supplier', 'contact_type', 'name', 'designation', 'email', 'phone', 'is_primary']
    list_filter = ['contact_type', 'is_primary']
    search_fields = ['supplier__name', 'name', 'email']


@admin.register(SupplierPerformance)
class SupplierPerformanceAdmin(admin.ModelAdmin):
    list_display = ['supplier', 'total_orders', 'on_time_delivery_rate', 'quality_rating', 
                   'delivery_rating', 'overall_rating', 'total_purchase_amount']
    list_filter = ['overall_rating']
    search_fields = ['supplier__name']
    readonly_fields = ['on_time_delivery_rate', 'created_at', 'updated_at']


@admin.register(SupplierDocument)
class SupplierDocumentAdmin(admin.ModelAdmin):
    list_display = ['supplier', 'document_type', 'title', 'expiry_date', 'uploaded_by', 'created_at']
    list_filter = ['document_type', 'expiry_date']
    search_fields = ['supplier__name', 'title']
    readonly_fields = ['created_at']


@admin.register(SupplierPayment)
class SupplierPaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_number', 'supplier', 'amount', 'payment_method', 'status', 
                   'processed_by', 'created_at']
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['payment_number', 'supplier__name', 'reference']
    readonly_fields = ['created_at', 'processed_at']


@admin.register(SupplierNote)
class SupplierNoteAdmin(admin.ModelAdmin):
    list_display = ['supplier', 'note', 'added_by', 'is_private', 'created_at']
    list_filter = ['is_private', 'created_at']
    search_fields = ['supplier__name', 'note']
    readonly_fields = ['created_at']


@admin.register(SupplierAgreement)
class SupplierAgreementAdmin(admin.ModelAdmin):
    list_display = ['agreement_number', 'supplier', 'title', 'start_date', 'end_date', 
                   'status', 'discount_percentage', 'created_at']
    list_filter = ['status', 'start_date', 'end_date']
    search_fields = ['agreement_number', 'supplier__name', 'title']
    readonly_fields = ['created_at', 'updated_at']
