from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import ProductReturn, WarrantyClaim
from .serializers import ProductReturnSerializer, WarrantyClaimSerializer


class ProductReturnViewSet(viewsets.ModelViewSet):
    queryset = ProductReturn.objects.select_related('sale', 'customer', 'branch', 'approved_by', 'processed_by').all()
    serializer_class = ProductReturnSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'reason', 'branch']
    search_fields = ['return_number', 'sale__sale_number', 'customer__name']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        return_obj = self.get_object()
        return_obj.status = 'approved'
        return_obj.approved_by = request.user
        return_obj.approved_at = timezone.now()
        return_obj.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        return_obj = self.get_object()
        if return_obj.status != 'approved':
            return Response({'error': 'Return must be approved first'}, status=status.HTTP_400_BAD_REQUEST)
        
        return_obj.status = 'processed'
        return_obj.processed_by = request.user
        return_obj.processed_at = timezone.now()
        return_obj.save()
        return Response({'status': 'processed'})


class WarrantyClaimViewSet(viewsets.ModelViewSet):
    queryset = WarrantyClaim.objects.select_related('product', 'customer', 'sale', 'approved_by').all()
    serializer_class = WarrantyClaimSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'warranty_type']
    search_fields = ['claim_number', 'product__name', 'customer__name']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        claim = self.get_object()
        claim.status = 'approved'
        claim.approved_by = request.user
        claim.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        claim = self.get_object()
        claim.status = 'completed'
        claim.resolution = request.data.get('resolution', '')
        claim.resolved_at = timezone.now()
        claim.save()
        return Response({'status': 'resolved'})
