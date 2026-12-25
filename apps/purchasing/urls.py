from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (PurchaseOrderViewSet, PurchaseOrderItemViewSet, GoodsReceiptViewSet,
                    GoodsReceiptItemViewSet, PurchaseReturnViewSet, PurchaseReturnItemViewSet,
                    SupplierInvoiceViewSet, ApprovalWorkflowViewSet)

router = DefaultRouter()
router.register(r'purchase-orders', PurchaseOrderViewSet)
router.register(r'purchase-order-items', PurchaseOrderItemViewSet)
router.register(r'goods-receipts', GoodsReceiptViewSet)
router.register(r'goods-receipt-items', GoodsReceiptItemViewSet)
router.register(r'purchase-returns', PurchaseReturnViewSet)
router.register(r'purchase-return-items', PurchaseReturnItemViewSet)
router.register(r'supplier-invoices', SupplierInvoiceViewSet)
router.register(r'approval-workflow', ApprovalWorkflowViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
