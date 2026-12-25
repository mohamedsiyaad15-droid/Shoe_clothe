from django.contrib import admin
from .models import OnlineStore, OnlineOrder, OnlineOrderItem, ProductSyncLog


class OnlineOrderItemInline(admin.TabularInline):
    model = OnlineOrderItem
    extra = 0


@admin.register(OnlineStore)
class OnlineStoreAdmin(admin.ModelAdmin):
    list_display = ['name', 'platform', 'store_url', 'is_active', 'auto_sync', 'last_sync_at']
    list_filter = ['platform', 'is_active', 'auto_sync']


@admin.register(OnlineOrder)
class OnlineOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'store', 'customer_name', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'store']
    search_fields = ['order_number', 'customer_name', 'customer_email']
    inlines = [OnlineOrderItemInline]


@admin.register(ProductSyncLog)
class ProductSyncLogAdmin(admin.ModelAdmin):
    list_display = ['store', 'sync_type', 'direction', 'status', 'records_synced', 'started_at']
    list_filter = ['status', 'sync_type', 'direction']
