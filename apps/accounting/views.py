from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import (Account, JournalEntry, JournalEntryLine, Transaction, BankAccount,
                    BankReconciliation, Budget, Tax, FinancialReport, Expense)
from .serializers import (AccountSerializer, JournalEntrySerializer, JournalEntryLineSerializer,
                         TransactionSerializer, BankAccountSerializer, BankReconciliationSerializer,
                         BudgetSerializer, TaxSerializer, FinancialReportSerializer, ExpenseSerializer)


class AccountViewSet(viewsets.ModelViewSet):
    queryset = Account.objects.select_related('parent_account').all()
    serializer_class = AccountSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['account_type', 'sub_type', 'is_active']
    search_fields = ['code', 'name']
    ordering_fields = ['code', 'name']
    ordering = ['code']


class JournalEntryViewSet(viewsets.ModelViewSet):
    queryset = JournalEntry.objects.select_related('created_by', 'posted_by', 'branch').prefetch_related('lines').all()
    serializer_class = JournalEntrySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'entry_type', 'branch']
    search_fields = ['entry_number', 'reference', 'description']
    ordering_fields = ['entry_date', 'created_at']
    ordering = ['-entry_date', '-created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def post(self, request, pk=None):
        je = self.get_object()
        if je.status != 'draft':
            return Response({'error': 'Only draft entries can be posted'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate debits equal credits
        total_debit = sum(line.debit for line in je.lines.all())
        total_credit = sum(line.credit for line in je.lines.all())
        
        if total_debit != total_credit:
            return Response({'error': 'Debits must equal credits'}, status=status.HTTP_400_BAD_REQUEST)
        
        je.status = 'posted'
        je.posted_by = request.user
        je.posted_at = timezone.now()
        je.save()
        
        # Update account balances
        for line in je.lines.all():
            account = line.account
            if line.debit > 0:
                account.balance += line.debit
            if line.credit > 0:
                account.balance -= line.credit
            account.save()
        
        return Response({'status': 'posted'})


class JournalEntryLineViewSet(viewsets.ModelViewSet):
    queryset = JournalEntryLine.objects.select_related('journal_entry', 'account').all()
    serializer_class = JournalEntryLineSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['journal_entry', 'account']
    ordering_fields = ['journal_entry', 'account']


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.select_related('account', 'contra_account', 'created_by', 'branch').all()
    serializer_class = TransactionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['transaction_type', 'payment_method', 'account', 'branch']
    search_fields = ['transaction_number', 'reference', 'description']
    ordering_fields = ['transaction_date', 'created_at']
    ordering = ['-transaction_date', '-created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class BankAccountViewSet(viewsets.ModelViewSet):
    queryset = BankAccount.objects.select_related('account').all()
    serializer_class = BankAccountSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['account_type', 'is_active', 'currency']
    search_fields = ['name', 'bank_name', 'account_number']
    ordering_fields = ['bank_name', 'name']


class BankReconciliationViewSet(viewsets.ModelViewSet):
    queryset = BankReconciliation.objects.select_related('bank_account', 'reconciled_by').all()
    serializer_class = BankReconciliationSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'bank_account']
    ordering_fields = ['reconciliation_date']
    ordering = ['-reconciliation_date']

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        reconciliation = self.get_object()
        reconciliation.status = 'completed'
        reconciliation.reconciled_by = request.user
        reconciliation.completed_at = timezone.now()
        reconciliation.save()
        return Response({'status': 'completed'})


class BudgetViewSet(viewsets.ModelViewSet):
    queryset = Budget.objects.select_related('account', 'branch').all()
    serializer_class = BudgetSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['period', 'status', 'account', 'branch']
    search_fields = ['name', 'account__name']
    ordering_fields = ['start_date']
    ordering = ['-start_date']


class TaxViewSet(viewsets.ModelViewSet):
    queryset = Tax.objects.select_related('account').all()
    serializer_class = TaxSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['tax_type', 'is_active']
    search_fields = ['name']
    ordering_fields = ['name']


class FinancialReportViewSet(viewsets.ModelViewSet):
    queryset = FinancialReport.objects.select_related('generated_by', 'branch').all()
    serializer_class = FinancialReportSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['report_type', 'period', 'branch']
    search_fields = ['notes']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user)


class ExpenseViewSet(viewsets.ModelViewSet):
    queryset = Expense.objects.select_related('account', 'approved_by', 'branch', 'created_by').all()
    serializer_class = ExpenseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'status', 'account', 'branch']
    search_fields = ['expense_number', 'description', 'vendor', 'reference']
    ordering_fields = ['expense_date']
    ordering = ['-expense_date']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        expense = self.get_object()
        expense.status = 'approved'
        expense.approved_by = request.user
        expense.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        expense = self.get_object()
        if expense.status != 'approved':
            return Response({'error': 'Expense must be approved first'}, status=status.HTTP_400_BAD_REQUEST)
        
        expense.status = 'paid'
        expense.paid_date = timezone.now().date()
        expense.save()
        return Response({'status': 'paid'})
