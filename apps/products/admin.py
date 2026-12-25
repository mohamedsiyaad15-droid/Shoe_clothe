from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import Category, Brand, Supplier, Product, ProductImage, PriceHistory, ProductReview, ProductTag


class CategoryResource(resources.ModelResource):
    class Meta:
        model = Category


@admin.register(Category)
class CategoryAdmin(ImportExportModelAdmin):
    resource_class = CategoryResource
    list_display = ['name', 'main_category', 'sub_category', 'is_active', 'created_at']
    list_filter = ['main_category', 'is_active']
    search_fields = ['name', 'sub_category']
    prepopulated_fields = {}


class BrandResource(resources.ModelResource):
    class Meta:
        model = Brand


@admin.register(Brand)
class BrandAdmin(ImportExportModelAdmin):
    resource_class = BrandResource
    list_display = ['name', 'country', 'is_active', 'created_at']
    list_filter = ['is_active', 'country']
    search_fields = ['name', 'country']


class SupplierResource(resources.ModelResource):
    class Meta:
        model = Supplier


@admin.register(Supplier)
class SupplierAdmin(ImportExportModelAdmin):
    resource_class = SupplierResource
    list_display = ['name', 'code', 'contact_person', 'email', 'phone', 'city', 'is_active', 'created_at']
    list_filter = ['is_active', 'country']
    search_fields = ['name', 'code', 'contact_person', 'email']


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image', 'alt_text', 'is_primary', 'order']


class ProductResource(resources.ModelResource):
    class Meta:
        model = Product


@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_class = ProductResource
    list_display = ['sku', 'name', 'category', 'brand', 'selling_price', 'stock_quantity', 'status', 'branch']
    list_filter = ['status', 'category', 'brand', 'branch']
    search_fields = ['sku', 'barcode', 'name', 'category__name']
    inlines = [ProductImageInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('sku', 'barcode', 'name', 'category', 'brand', 'supplier', 'branch', 'status')
        }),
        ('Pricing', {
            'fields': ('purchase_price', 'selling_price', 'discount_percentage', 'tax_percentage')
        }),
        ('Product Details', {
            'fields': ('material', 'color', 'size', 'weight', 'capacity', 'dimensions')
        }),
        ('Images & Description', {
            'fields': ('image', 'description')
        }),
        ('Inventory', {
            'fields': ('stock_quantity', 'minimum_stock_level', 'reorder_quantity')
        }),
        ('Warranty & Origin', {
            'fields': ('warranty_months', 'country_of_origin')
        }),
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'alt_text', 'is_primary', 'order', 'created_at']
    list_filter = ['is_primary']
    search_fields = ['product__name', 'alt_text']


@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display = ['product', 'purchase_price', 'selling_price', 'discount_percentage', 'changed_by', 'changed_at']
    list_filter = ['changed_at']
    search_fields = ['product__name']
    readonly_fields = ['changed_at']


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'customer', 'rating', 'is_verified_purchase', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_verified_purchase', 'is_approved']
    search_fields = ['product__name', 'title', 'comment']


@admin.register(ProductTag)
class ProductTagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
