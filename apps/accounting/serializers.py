from rest_framework import serializers
from .models import (Account, JournalEntry, JournalEntryLine, Transaction, BankAccount,
                    BankReconciliation, Budget, Tax, FinancialReport, Expense)


class AccountSerializer(serializers.ModelSerializer):
    parent_account_name = serializers.CharField(source='parent_account.name', read_only=True)

    class Meta:
        model = Account
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class JournalEntryLineSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)
    account_code = serializers.CharField(source='account.code', read_only=True)

    class Meta:
        model = JournalEntryLine
        fields = '__all__'


class JournalEntrySerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    posted_by_name = serializers.CharField(source='posted_by.username', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    lines = JournalEntryLineSerializer(many=True, read_only=True)

    class Meta:
        model = JournalEntry
        fields = '__all__'
        read_only_fields = ['entry_number', 'created_at', 'updated_at', 'posted_at']


class TransactionSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)
    contra_account_name = serializers.CharField(source='contra_account.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)

    class Meta:
        model = Transaction
        fields = '__all__'
        read_only_fields = ['transaction_number', 'created_at']


class BankAccountSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)

    class Meta:
        model = BankAccount
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class BankReconciliationSerializer(serializers.ModelSerializer):
    bank_account_name = serializers.CharField(source='bank_account.name', read_only=True)
    reconciled_by_name = serializers.CharField(source='reconciled_by.username', read_only=True)

    class Meta:
        model = BankReconciliation
        fields = '__all__'
        read_only_fields = ['created_at', 'completed_at']


class BudgetSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)

    class Meta:
        model = Budget
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class TaxSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)

    class Meta:
        model = Tax
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class FinancialReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.CharField(source='generated_by.username', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)

    class Meta:
        model = FinancialReport
        fields = '__all__'
        read_only_fields = ['created_at']


class ExpenseSerializer(serializers.ModelSerializer):
    account_name = serializers.CharField(source='account.name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = Expense
        fields = '__all__'
        read_only_fields = ['expense_number', 'created_at', 'updated_at']
