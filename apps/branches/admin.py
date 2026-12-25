from django.contrib import admin
from .models import Branch, BranchTransfer, BranchTransferItem, BranchExpense


class BranchTransferItemInline(admin.TabularInline):
    model = BranchTransferItem
    extra = 1


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'city', 'country', 'phone', 'is_active']
    list_filter = ['is_active', 'country']
    search_fields = ['name', 'code', 'city']


@admin.register(BranchTransfer)
class BranchTransferAdmin(admin.ModelAdmin):
    list_display = ['transfer_number', 'from_branch', 'to_branch', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['transfer_number', 'from_branch__name', 'to_branch__name']
    inlines = [BranchTransferItemInline]
    readonly_fields = ['created_at', 'approved_at', 'received_at']


@admin.register(BranchExpense)
class BranchExpenseAdmin(admin.ModelAdmin):
    list_display = ['branch', 'category', 'amount', 'expense_date', 'approved_by']
    list_filter = ['category', 'expense_date', 'branch']
    search_fields = ['branch__name', 'description']
    readonly_fields = ['created_at']
