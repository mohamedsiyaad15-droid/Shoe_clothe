from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import (Warehouse, WarehouseLocation, Stock, StockMovement, StockTransfer,
                    StockTransferItem, StockAdjustment, PhysicalCount, PhysicalCountItem,
                    LowStockAlert, OverstockAlert)
from .serializers import (WarehouseSerializer, WarehouseLocationSerializer, StockSerializer,
                         StockMovementSerializer, StockTransferSerializer, StockTransferItemSerializer,
                         StockAdjustmentSerializer, PhysicalCountSerializer, PhysicalCountItemSerializer,
                         LowStockAlertSerializer, OverstockAlertSerializer)


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.select_related('branch', 'manager').all()
    serializer_class = WarehouseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['branch', 'is_active']
    search_fields = ['name', 'code']
    ordering_fields = ['name', 'created_at']


class WarehouseLocationViewSet(viewsets.ModelViewSet):
    queryset = WarehouseLocation.objects.select_related('warehouse').all()
    serializer_class = WarehouseLocationSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['warehouse', 'is_active']
    search_fields = ['zone', 'aisle', 'shelf']
    ordering_fields = ['warehouse', 'zone', 'aisle']


class StockViewSet(viewsets.ModelViewSet):
    queryset = Stock.objects.select_related('product', 'warehouse', 'location').all()
    serializer_class = StockSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['warehouse', 'location', 'product']
    search_fields = ['product__name', 'product__sku', 'batch_number']
    ordering_fields = ['product', 'warehouse', 'quantity']

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        from django.db.models import F
        low_stock = self.queryset.filter(quantity__lte=F('product__minimum_stock_level'))
        serializer = self.get_serializer(low_stock, many=True)
        return Response(serializer.data)


class StockMovementViewSet(viewsets.ModelViewSet):
    queryset = StockMovement.objects.select_related('product', 'warehouse', 'performed_by').all()
    serializer_class = StockMovementSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['movement_type', 'warehouse', 'product']
    search_fields = ['product__name', 'reference']
    ordering_fields = ['created_at']
    ordering = ['-created_at']


class StockTransferViewSet(viewsets.ModelViewSet):
    queryset = StockTransfer.objects.select_related('from_warehouse', 'to_warehouse', 'requested_by', 'approved_by').prefetch_related('items').all()
    serializer_class = StockTransferSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'from_warehouse', 'to_warehouse']
    search_fields = ['transfer_number', 'from_warehouse__name', 'to_warehouse__name']
    ordering_fields = ['requested_at']
    ordering = ['-requested_at']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        transfer = self.get_object()
        transfer.status = 'in_transit'
        transfer.approved_by = request.user
        transfer.approved_at = timezone.now()
        transfer.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        from django.utils import timezone
        transfer = self.get_object()
        transfer.status = 'completed'
        transfer.received_at = timezone.now()
        transfer.save()
        
        # Update stock quantities
        for item in transfer.items:
            # Reduce from source warehouse
            source_stock, _ = Stock.objects.get_or_create(
                product=item.product,
                warehouse=transfer.from_warehouse
            )
            source_stock.quantity -= item.quantity
            source_stock.save()
            
            # Add to destination warehouse
            dest_stock, _ = Stock.objects.get_or_create(
                product=item.product,
                warehouse=transfer.to_warehouse
            )
            dest_stock.quantity += item.quantity_received
            dest_stock.save()
        
        return Response({'status': 'completed'})


class StockTransferItemViewSet(viewsets.ModelViewSet):
    queryset = StockTransferItem.objects.select_related('transfer', 'product').all()
    serializer_class = StockTransferItemSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['transfer', 'product']
    ordering_fields = ['transfer', 'product']


class StockAdjustmentViewSet(viewsets.ModelViewSet):
    queryset = StockAdjustment.objects.select_related('warehouse', 'product', 'performed_by', 'approved_by').all()
    serializer_class = StockAdjustmentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['warehouse', 'adjustment_type', 'reason']
    search_fields = ['adjustment_number', 'product__name']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(performed_by=self.request.user)


class PhysicalCountViewSet(viewsets.ModelViewSet):
    queryset = PhysicalCount.objects.select_related('warehouse', 'supervised_by').prefetch_related('items').all()
    serializer_class = PhysicalCountSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'warehouse']
    search_fields = ['count_number', 'warehouse__name']
    ordering_fields = ['scheduled_date']
    ordering = ['-scheduled_date']

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        from django.utils import timezone
        count = self.get_object()
        count.status = 'in_progress'
        count.started_at = timezone.now()
        count.save()
        return Response({'status': 'started'})

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        from django.utils import timezone
        count = self.get_object()
        count.status = 'completed'
        count.completed_at = timezone.now()
        count.save()
        return Response({'status': 'completed'})


class PhysicalCountItemViewSet(viewsets.ModelViewSet):
    queryset = PhysicalCountItem.objects.select_related('count', 'product', 'counted_by').all()
    serializer_class = PhysicalCountItemSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['count', 'product']
    ordering_fields = ['count', 'product']


class LowStockAlertViewSet(viewsets.ModelViewSet):
    queryset = LowStockAlert.objects.select_related('product', 'warehouse').all()
    serializer_class = LowStockAlertSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'warehouse']
    search_fields = ['product__name', 'warehouse__name']
    ordering_fields = ['notified_at']
    ordering = ['-notified_at']


class OverstockAlertViewSet(viewsets.ModelViewSet):
    queryset = OverstockAlert.objects.select_related('product', 'warehouse').all()
    serializer_class = OverstockAlertSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'warehouse']
    search_fields = ['product__name', 'warehouse__name']
    ordering_fields = ['notified_at']
    ordering = ['-notified_at']
