from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import (Warehouse, WarehouseLocation, Stock, StockMovement, StockTransfer,
                    StockTransferItem, StockAdjustment, PhysicalCount, PhysicalCountItem,
                    LowStockAlert, OverstockAlert)


class WarehouseResource(resources.ModelResource):
    class Meta:
        model = Warehouse


class WarehouseLocationInline(admin.TabularInline):
    model = WarehouseLocation
    extra = 1


@admin.register(Warehouse)
class WarehouseAdmin(ImportExportModelAdmin):
    resource_class = WarehouseResource
    list_display = ['name', 'code', 'branch', 'manager', 'capacity', 'is_active', 'created_at']
    list_filter = ['is_active', 'branch']
    search_fields = ['name', 'code', 'branch__name']
    inlines = [WarehouseLocationInline]


@admin.register(WarehouseLocation)
class WarehouseLocationAdmin(admin.ModelAdmin):
    list_display = ['warehouse', 'zone', 'aisle', 'shelf', 'bin', 'is_active']
    list_filter = ['warehouse', 'is_active']
    search_fields = ['warehouse__name', 'zone', 'aisle']


class StockResource(resources.ModelResource):
    class Meta:
        model = Stock


@admin.register(Stock)
class StockAdmin(ImportExportModelAdmin):
    resource_class = StockResource
    list_display = ['product', 'warehouse', 'location', 'quantity', 'reserved_quantity', 
                   'available_quantity', 'batch_number', 'expiry_date']
    list_filter = ['warehouse', 'location']
    search_fields = ['product__name', 'product__sku', 'batch_number']
    readonly_fields = ['available_quantity']


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['movement_type', 'product', 'warehouse', 'quantity', 'reference', 
                   'performed_by', 'created_at']
    list_filter = ['movement_type', 'warehouse', 'created_at']
    search_fields = ['product__name', 'reference']
    readonly_fields = ['created_at']


class StockTransferItemInline(admin.TabularInline):
    model = StockTransferItem
    extra = 1


@admin.register(StockTransfer)
class StockTransferAdmin(admin.ModelAdmin):
    list_display = ['transfer_number', 'from_warehouse', 'to_warehouse', 'status', 
                   'requested_by', 'requested_at']
    list_filter = ['status', 'from_warehouse', 'to_warehouse']
    search_fields = ['transfer_number', 'from_warehouse__name', 'to_warehouse__name']
    inlines = [StockTransferItemInline]
    readonly_fields = ['requested_at', 'approved_at', 'shipped_at', 'received_at']


@admin.register(StockAdjustment)
class StockAdjustmentAdmin(admin.ModelAdmin):
    list_display = ['adjustment_number', 'warehouse', 'product', 'adjustment_type', 
                   'reason', 'difference', 'performed_by', 'created_at']
    list_filter = ['adjustment_type', 'reason', 'warehouse', 'created_at']
    search_fields = ['adjustment_number', 'product__name']
    readonly_fields = ['created_at', 'approved_at']


class PhysicalCountItemInline(admin.TabularInline):
    model = PhysicalCountItem
    extra = 1


@admin.register(PhysicalCount)
class PhysicalCountAdmin(admin.ModelAdmin):
    list_display = ['count_number', 'warehouse', 'status', 'scheduled_date', 
                   'started_at', 'completed_at', 'supervised_by']
    list_filter = ['status', 'warehouse', 'scheduled_date']
    search_fields = ['count_number', 'warehouse__name']
    inlines = [PhysicalCountItemInline]
    readonly_fields = ['started_at', 'completed_at']


@admin.register(LowStockAlert)
class LowStockAlertAdmin(admin.ModelAdmin):
    list_display = ['product', 'warehouse', 'current_quantity', 'minimum_quantity', 
                   'status', 'notified_at', 'resolved_at']
    list_filter = ['status', 'warehouse', 'notified_at']
    search_fields = ['product__name', 'warehouse__name']
    readonly_fields = ['notified_at', 'resolved_at']


@admin.register(OverstockAlert)
class OverstockAlertAdmin(admin.ModelAdmin):
    list_display = ['product', 'warehouse', 'current_quantity', 'maximum_quantity', 
                   'status', 'notified_at', 'resolved_at']
    list_filter = ['status', 'warehouse', 'notified_at']
    search_fields = ['product__name', 'warehouse__name']
    readonly_fields = ['notified_at', 'resolved_at']
