from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (AccountViewSet, JournalEntryViewSet, JournalEntryLineViewSet, TransactionViewSet,
                    BankAccountViewSet, BankReconciliationViewSet, BudgetViewSet, TaxViewSet,
                    FinancialReportViewSet, ExpenseViewSet)

router = DefaultRouter()
router.register(r'accounts', AccountViewSet)
router.register(r'journal-entries', JournalEntryViewSet)
router.register(r'journal-entry-lines', JournalEntryLineViewSet)
router.register(r'transactions', TransactionViewSet)
router.register(r'bank-accounts', BankAccountViewSet)
router.register(r'bank-reconciliations', BankReconciliationViewSet)
router.register(r'budgets', BudgetViewSet)
router.register(r'taxes', TaxViewSet)
router.register(r'financial-reports', FinancialReportViewSet)
router.register(r'expenses', ExpenseViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
