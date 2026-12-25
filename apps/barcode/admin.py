from django.contrib import admin
from .models import Barcode, LabelTemplate


@admin.register(Barcode)
class BarcodeAdmin(admin.ModelAdmin):
    list_display = ['product', 'barcode_type', 'barcode_value', 'is_primary', 'created_at']
    list_filter = ['barcode_type', 'is_primary']
    search_fields = ['product__name', 'barcode_value']
    readonly_fields = ['created_at']


@admin.register(LabelTemplate)
class LabelTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'width', 'height', 'is_default']
    list_filter = ['is_default']
    search_fields = ['name']
