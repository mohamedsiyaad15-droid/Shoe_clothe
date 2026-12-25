from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import (PurchaseOrder, PurchaseOrderItem, GoodsReceipt, GoodsReceiptItem,
                    PurchaseReturn, PurchaseReturnItem, SupplierInvoice, ApprovalWorkflow)


class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 1


class ApprovalWorkflowInline(admin.TabularInline):
    model = ApprovalWorkflow
    extra = 0
    readonly_fields = ['created_at', 'approved_at']


class PurchaseOrderResource(resources.ModelResource):
    class Meta:
        model = PurchaseOrder


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(ImportExportModelAdmin):
    resource_class = PurchaseOrderResource
    list_display = ['order_number', 'supplier', 'branch', 'warehouse', 'total_amount', 
                   'status', 'priority', 'order_date', 'expected_delivery_date']
    list_filter = ['status', 'priority', 'branch', 'order_date']
    search_fields = ['order_number', 'supplier__name', 'reference']
    inlines = [PurchaseOrderItemInline, ApprovalWorkflowInline]
    readonly_fields = ['order_number', 'created_at', 'updated_at', 'approved_at']


@admin.register(PurchaseOrderItem)
class PurchaseOrderItemAdmin(admin.ModelAdmin):
    list_display = ['purchase_order', 'product', 'quantity', 'quantity_received', 'unit_cost', 'total']
    list_filter = ['purchase_order__status']
    search_fields = ['purchase_order__order_number', 'product__name']


class GoodsReceiptItemInline(admin.TabularInline):
    model = GoodsReceiptItem
    extra = 1


@admin.register(GoodsReceipt)
class GoodsReceiptAdmin(admin.ModelAdmin):
    list_display = ['receipt_number', 'purchase_order', 'warehouse', 'received_date', 
                   'received_by', 'status']
    list_filter = ['status', 'received_date', 'warehouse']
    search_fields = ['receipt_number', 'purchase_order__order_number']
    inlines = [GoodsReceiptItemInline]
    readonly_fields = ['created_at', 'updated_at']


@admin.register(GoodsReceiptItem)
class GoodsReceiptItemAdmin(admin.ModelAdmin):
    list_display = ['goods_receipt', 'product', 'quantity', 'unit_cost', 'batch_number', 'condition']
    list_filter = ['condition']
    search_fields = ['goods_receipt__receipt_number', 'product__name', 'batch_number']


class PurchaseReturnItemInline(admin.TabularInline):
    model = PurchaseReturnItem
    extra = 1


@admin.register(PurchaseReturn)
class PurchaseReturnAdmin(admin.ModelAdmin):
    list_display = ['return_number', 'purchase_order', 'supplier', 'warehouse', 'reason', 
                   'status', 'return_date']
    list_filter = ['status', 'reason', 'return_date']
    search_fields = ['return_number', 'purchase_order__order_number', 'supplier__name']
    inlines = [PurchaseReturnItemInline]
    readonly_fields = ['created_at', 'updated_at']


@admin.register(PurchaseReturnItem)
class PurchaseReturnItemAdmin(admin.ModelAdmin):
    list_display = ['purchase_return', 'product', 'quantity', 'unit_cost', 'batch_number']
    search_fields = ['purchase_return__return_number', 'product__name']


@admin.register(SupplierInvoice)
class SupplierInvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'supplier', 'purchase_order', 'total_amount', 'paid_amount', 
                   'balance_amount', 'status', 'invoice_date', 'due_date']
    list_filter = ['status', 'invoice_date', 'due_date']
    search_fields = ['invoice_number', 'supplier__name', 'purchase_order__order_number']
    readonly_fields = ['created_at', 'updated_at', 'is_overdue']


@admin.register(ApprovalWorkflow)
class ApprovalWorkflowAdmin(admin.ModelAdmin):
    list_display = ['purchase_order', 'approver', 'status', 'approved_at', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['purchase_order__order_number', 'approver__username']
    readonly_fields = ['created_at', 'approved_at']
