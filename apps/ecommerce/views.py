from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import OnlineStore, OnlineOrder, OnlineOrderItem, ProductSyncLog
from .serializers import (OnlineStoreSerializer, OnlineOrderSerializer,
                          ProductSyncLogSerializer)


class OnlineStoreViewSet(viewsets.ModelViewSet):
    queryset = OnlineStore.objects.all()
    serializer_class = OnlineStoreSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'store_url', 'platform']
    ordering_fields = ['name', 'created_at', 'last_sync_at']
    ordering = ['name']

    @action(detail=True, methods=['post'])
    def sync(self, request, pk=None):
        """
        Trigger a synchronization with the online store.

        Platform-specific API adapters should be implemented here
        (e.g. Shopify REST API, WooCommerce REST API). For now this
        records a sync log entry and updates last_sync_at.
        """
        store = self.get_object()
        sync_type = request.data.get('sync_type', 'full')
        direction = request.data.get('direction', 'both')

        log = ProductSyncLog.objects.create(
            store=store,
            sync_type=sync_type,
            direction=direction,
            status='in_progress',
            triggered_by=request.user if request.user.is_authenticated else None,
        )
        try:
            # TODO: call platform adapter (Shopify/WooCommerce/custom) here
            records = 0
            log.records_synced = records
            log.status = 'success'
            log.message = 'Sync completed (adapter pending implementation)'
        except Exception as e:
            log.status = 'failed'
            log.message = str(e)
        log.completed_at = timezone.now()
        log.save()

        store.last_sync_at = timezone.now()
        store.save(update_fields=['last_sync_at', 'updated_at'])

        return Response({
            'status': log.status,
            'sync_log': ProductSyncLogSerializer(log).data,
        })


class OnlineOrderViewSet(viewsets.ModelViewSet):
    queryset = OnlineOrder.objects.select_related('store').prefetch_related('items').all()
    serializer_class = OnlineOrderSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['order_number', 'customer_name', 'customer_email', 'store__name']
    ordering_fields = ['created_at', 'total_amount', 'status']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = super().get_queryset()
        store = self.request.query_params.get('store')
        order_status = self.request.query_params.get('status')
        if store:
            qs = qs.filter(store_id=store)
        if order_status:
            qs = qs.filter(status=order_status)
        return qs

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        order = self.get_object()
        new_status = request.data.get('status')
        valid = [c[0] for c in OnlineOrder.STATUS_CHOICES]
        if new_status not in valid:
            return Response({'error': f'Invalid status. Choose from: {valid}'},
                            status=status.HTTP_400_BAD_REQUEST)
        order.status = new_status
        order.save(update_fields=['status', 'updated_at'])
        return Response(OnlineOrderSerializer(order).data)


class ProductSyncLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ProductSyncLog.objects.select_related('store', 'triggered_by').all()
    serializer_class = ProductSyncLogSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['store__name', 'message']
    ordering_fields = ['started_at', 'status', 'sync_type']
    ordering = ['-started_at']

    def get_queryset(self):
        qs = super().get_queryset()
        store = self.request.query_params.get('store')
        sync_status = self.request.query_params.get('status')
        if store:
            qs = qs.filter(store_id=store)
        if sync_status:
            qs = qs.filter(status=sync_status)
        return qs
