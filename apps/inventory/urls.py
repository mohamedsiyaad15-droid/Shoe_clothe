from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (WarehouseViewSet, WarehouseLocationViewSet, StockViewSet, StockMovementViewSet,
                    StockTransferViewSet, StockTransferItemViewSet, StockAdjustmentViewSet,
                    PhysicalCountViewSet, PhysicalCountItemViewSet, LowStockAlertViewSet, OverstockAlertViewSet)

router = DefaultRouter()
router.register(r'warehouses', WarehouseViewSet)
router.register(r'warehouse-locations', WarehouseLocationViewSet)
router.register(r'stocks', StockViewSet)
router.register(r'stock-movements', StockMovementViewSet)
router.register(r'stock-transfers', StockTransferViewSet)
router.register(r'stock-transfer-items', StockTransferItemViewSet)
router.register(r'stock-adjustments', StockAdjustmentViewSet)
router.register(r'physical-counts', PhysicalCountViewSet)
router.register(r'physical-count-items', PhysicalCountItemViewSet)
router.register(r'low-stock-alerts', LowStockAlertViewSet)
router.register(r'overstock-alerts', OverstockAlertViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
