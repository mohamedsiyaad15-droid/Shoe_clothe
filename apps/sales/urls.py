from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (SaleViewSet, SaleItemViewSet, PaymentViewSet, HoldOrderViewSet,
                    RefundViewSet, RefundItemViewSet, ExchangeViewSet, ExchangeItemViewSet,
                    CashDrawerViewSet, CashDrawerTransactionViewSet)

router = DefaultRouter()
router.register(r'sales', SaleViewSet)
router.register(r'sale-items', SaleItemViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'hold-orders', HoldOrderViewSet)
router.register(r'refunds', RefundViewSet)
router.register(r'refund-items', RefundItemViewSet)
router.register(r'exchanges', ExchangeViewSet)
router.register(r'exchange-items', ExchangeItemViewSet)
router.register(r'cash-drawers', CashDrawerViewSet)
router.register(r'cash-drawer-transactions', CashDrawerTransactionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
