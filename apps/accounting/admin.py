from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import (Account, JournalEntry, JournalEntryLine, Transaction, BankAccount,
                    BankReconciliation, Budget, Tax, FinancialReport, Expense)


class JournalEntryLineInline(admin.TabularInline):
    model = JournalEntryLine
    extra = 1


class AccountResource(resources.ModelResource):
    class Meta:
        model = Account


@admin.register(Account)
class AccountAdmin(ImportExportModelAdmin):
    resource_class = AccountResource
    list_display = ['code', 'name', 'account_type', 'sub_type', 'balance', 'is_active']
    list_filter = ['account_type', 'sub_type', 'is_active']
    search_fields = ['code', 'name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ['entry_number', 'entry_date', 'entry_type', 'status', 'branch', 'created_by', 'posted_at']
    list_filter = ['status', 'entry_type', 'entry_date', 'branch']
    search_fields = ['entry_number', 'reference', 'description']
    inlines = [JournalEntryLineInline]
    readonly_fields = ['entry_number', 'created_at', 'updated_at', 'posted_at']


@admin.register(JournalEntryLine)
class JournalEntryLineAdmin(admin.ModelAdmin):
    list_display = ['journal_entry', 'account', 'debit', 'credit', 'cost_center']
    list_filter = ['account__account_type']
    search_fields = ['journal_entry__entry_number', 'account__name', 'description']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_number', 'transaction_type', 'transaction_date', 'account', 
                   'amount', 'payment_method', 'branch']
    list_filter = ['transaction_type', 'payment_method', 'transaction_date', 'branch']
    search_fields = ['transaction_number', 'reference', 'description']
    readonly_fields = ['created_at']


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ['name', 'bank_name', 'account_number', 'account_type', 'currency', 'balance', 'is_active']
    list_filter = ['account_type', 'is_active', 'currency']
    search_fields = ['name', 'bank_name', 'account_number']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(BankReconciliation)
class BankReconciliationAdmin(admin.ModelAdmin):
    list_display = ['bank_account', 'reconciliation_date', 'statement_balance', 'book_balance', 
                   'difference', 'status', 'completed_at']
    list_filter = ['status', 'reconciliation_date']
    search_fields = ['bank_account__name']
    readonly_fields = ['created_at', 'completed_at']


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ['name', 'account', 'period', 'start_date', 'end_date', 'budgeted_amount', 
                   'actual_amount', 'variance', 'status']
    list_filter = ['period', 'status', 'start_date']
    search_fields = ['name', 'account__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Tax)
class TaxAdmin(admin.ModelAdmin):
    list_display = ['name', 'tax_type', 'rate', 'account', 'effective_date', 'expiry_date', 'is_active']
    list_filter = ['tax_type', 'is_active', 'effective_date']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(FinancialReport)
class FinancialReportAdmin(admin.ModelAdmin):
    list_display = ['report_type', 'period', 'start_date', 'end_date', 'branch', 'generated_by', 'created_at']
    list_filter = ['report_type', 'period', 'branch']
    search_fields = ['notes']
    readonly_fields = ['created_at']


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['expense_number', 'category', 'amount', 'expense_date', 'due_date', 
                   'status', 'account', 'branch', 'created_by']
    list_filter = ['category', 'status', 'expense_date', 'branch']
    search_fields = ['expense_number', 'description', 'vendor', 'reference']
    readonly_fields = ['expense_number', 'created_at', 'updated_at']
