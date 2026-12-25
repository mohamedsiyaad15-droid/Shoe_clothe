from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import (Customer, CustomerAddress, LoyaltyTransaction, CreditTransaction,
                    CustomerNote, CustomerPreference, CustomerFeedback)


class CustomerAddressInline(admin.TabularInline):
    model = CustomerAddress
    extra = 1


class CustomerNoteInline(admin.TabularInline):
    model = CustomerNote
    extra = 1


class CustomerResource(resources.ModelResource):
    class Meta:
        model = Customer


@admin.register(Customer)
class CustomerAdmin(ImportExportModelAdmin):
    resource_class = CustomerResource
    list_display = ['customer_number', 'name', 'email', 'phone', 'membership_level', 
                   'loyalty_points', 'current_balance', 'status', 'created_at']
    list_filter = ['membership_level', 'status', 'branch', 'created_at']
    search_fields = ['customer_number', 'name', 'email', 'phone']
    inlines = [CustomerAddressInline, CustomerNoteInline]
    readonly_fields = ['customer_number', 'available_credit', 'created_at', 'updated_at']


@admin.register(CustomerAddress)
class CustomerAddressAdmin(admin.ModelAdmin):
    list_display = ['customer', 'address_type', 'city', 'state', 'country', 'is_default']
    list_filter = ['address_type', 'is_default']
    search_fields = ['customer__name', 'city', 'state']


@admin.register(LoyaltyTransaction)
class LoyaltyTransactionAdmin(admin.ModelAdmin):
    list_display = ['customer', 'transaction_type', 'points', 'reference', 'created_at']
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['customer__name', 'reference']
    readonly_fields = ['created_at']


@admin.register(CreditTransaction)
class CreditTransactionAdmin(admin.ModelAdmin):
    list_display = ['customer', 'transaction_type', 'amount', 'balance_after', 'reference', 'created_at']
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['customer__name', 'reference']
    readonly_fields = ['created_at']


@admin.register(CustomerNote)
class CustomerNoteAdmin(admin.ModelAdmin):
    list_display = ['customer', 'note', 'added_by', 'is_private', 'created_at']
    list_filter = ['is_private', 'created_at']
    search_fields = ['customer__name', 'note']
    readonly_fields = ['created_at']


@admin.register(CustomerPreference)
class CustomerPreferenceAdmin(admin.ModelAdmin):
    list_display = ['customer', 'language_preference', 'currency_preference', 
                   'receive_email_notifications', 'receive_sms_notifications']
    list_filter = ['language_preference', 'currency_preference', 'receive_email_notifications']
    search_fields = ['customer__name']


@admin.register(CustomerFeedback)
class CustomerFeedbackAdmin(admin.ModelAdmin):
    list_display = ['customer', 'rating', 'category', 'subject', 'is_resolved', 'created_at']
    list_filter = ['rating', 'is_resolved', 'category', 'created_at']
    search_fields = ['customer__name', 'subject', 'message']
    readonly_fields = ['created_at', 'resolved_at']
