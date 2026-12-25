from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import (Sale, SaleItem, Payment, HoldOrder, Refund, RefundItem,
                    Exchange, ExchangeItem, CashDrawer, CashDrawerTransaction)


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    readonly_fields = ['subtotal', 'total']


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


class SaleResource(resources.ModelResource):
    class Meta:
        model = Sale


@admin.register(Sale)
class SaleAdmin(ImportExportModelAdmin):
    resource_class = SaleResource
    list_display = ['sale_number', 'branch', 'customer', 'cashier', 'total_amount', 
                   'payment_method', 'status', 'created_at']
    list_filter = ['status', 'payment_method', 'branch', 'created_at']
    search_fields = ['sale_number', 'customer__name', 'cashier__username']
    inlines = [SaleItemInline, PaymentInline]
    readonly_fields = ['sale_number', 'created_at', 'updated_at']


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ['sale', 'product', 'quantity', 'unit_price', 'discount_amount', 'total']
    list_filter = ['sale__status', 'product__category']
    search_fields = ['sale__sale_number', 'product__name']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['sale', 'payment_type', 'amount', 'payment_method', 'processed_by', 'created_at']
    list_filter = ['payment_type', 'payment_method', 'created_at']
    search_fields = ['sale__sale_number', 'payment_reference']


@admin.register(HoldOrder)
class HoldOrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'branch', 'cashier', 'customer', 'subtotal', 'created_at', 'expires_at']
    list_filter = ['branch', 'created_at']
    search_fields = ['cashier__username', 'customer__name']


class RefundItemInline(admin.TabularInline):
    model = RefundItem
    extra = 0


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = ['refund_number', 'sale', 'reason', 'refund_amount', 'status', 
                   'requested_by', 'created_at']
    list_filter = ['status', 'reason', 'created_at']
    search_fields = ['refund_number', 'sale__sale_number']
    inlines = [RefundItemInline]
    readonly_fields = ['created_at', 'approved_at', 'processed_at']


@admin.register(Exchange)
class ExchangeAdmin(admin.ModelAdmin):
    list_display = ['exchange_number', 'sale', 'status', 'price_difference', 
                   'processed_by', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['exchange_number', 'sale__sale_number']
    readonly_fields = ['created_at', 'completed_at']


@admin.register(CashDrawer)
class CashDrawerAdmin(admin.ModelAdmin):
    list_display = ['drawer_number', 'branch', 'cashier', 'opening_amount', 
                   'current_amount', 'status', 'opened_at']
    list_filter = ['status', 'branch', 'opened_at']
    search_fields = ['drawer_number', 'cashier__username']
    readonly_fields = ['opened_at', 'closed_at']


@admin.register(CashDrawerTransaction)
class CashDrawerTransactionAdmin(admin.ModelAdmin):
    list_display = ['drawer', 'transaction_type', 'amount', 'performed_by', 'created_at']
    list_filter = ['transaction_type', 'drawer', 'created_at']
    search_fields = ['drawer__drawer_number', 'reference']
    readonly_fields = ['created_at']
