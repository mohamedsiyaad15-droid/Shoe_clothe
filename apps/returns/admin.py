from django.contrib import admin
from .models import ProductReturn, WarrantyClaim


@admin.register(ProductReturn)
class ProductReturnAdmin(admin.ModelAdmin):
    list_display = ['return_number', 'sale', 'customer', 'reason', 'status', 'refund_amount', 'created_at']
    list_filter = ['status', 'reason', 'created_at']
    search_fields = ['return_number', 'sale__sale_number', 'customer__name']
    readonly_fields = ['created_at', 'approved_at', 'processed_at']


@admin.register(WarrantyClaim)
class WarrantyClaimAdmin(admin.ModelAdmin):
    list_display = ['claim_number', 'product', 'customer', 'warranty_type', 'status', 'created_at']
    list_filter = ['status', 'warranty_type', 'created_at']
    search_fields = ['claim_number', 'product__name', 'customer__name']
    readonly_fields = ['created_at', 'resolved_at']
