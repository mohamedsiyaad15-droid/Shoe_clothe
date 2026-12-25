from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import (Supplier, SupplierContact, SupplierPerformance, SupplierDocument,
                    SupplierPayment, SupplierNote, SupplierAgreement)
from .serializers import (SupplierSerializer, SupplierListSerializer, SupplierContactSerializer,
                         SupplierPerformanceSerializer, SupplierDocumentSerializer, SupplierPaymentSerializer,
                         SupplierNoteSerializer, SupplierAgreementSerializer)


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.prefetch_related('contacts', 'documents', 'supplier_notes', 'agreements').all()
    serializer_class = SupplierSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'country']
    search_fields = ['name', 'code', 'contact_person', 'email']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']

    def get_serializer_class(self):
        if self.action == 'list':
            return SupplierListSerializer
        return SupplierSerializer

    @action(detail=True, methods=['get'])
    def performance(self, request, pk=None):
        supplier = self.get_object()
        performance, created = SupplierPerformance.objects.get_or_create(supplier=supplier)
        serializer = SupplierPerformanceSerializer(performance)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def make_payment(self, request, pk=None):
        supplier = self.get_object()
        amount = request.data.get('amount', 0)
        
        payment = SupplierPayment.objects.create(
            supplier=supplier,
            payment_number=f'PAY{supplier.code}{timezone.now().strftime("%Y%m%d%H%M%S")}',
            amount=amount,
            payment_method=request.data.get('payment_method', 'bank_transfer'),
            reference=request.data.get('reference', ''),
            notes=request.data.get('notes', ''),
            processed_by=request.user
        )
        
        supplier.current_balance -= amount
        supplier.save()
        
        return Response({'payment_id': payment.id, 'current_balance': supplier.current_balance})


class SupplierContactViewSet(viewsets.ModelViewSet):
    queryset = SupplierContact.objects.select_related('supplier').all()
    serializer_class = SupplierContactSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['supplier', 'contact_type', 'is_primary']
    ordering_fields = ['supplier', 'contact_type']


class SupplierPerformanceViewSet(viewsets.ModelViewSet):
    queryset = SupplierPerformance.objects.select_related('supplier').all()
    serializer_class = SupplierPerformanceSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['supplier__name']
    ordering_fields = ['overall_rating', 'total_purchase_amount']


class SupplierDocumentViewSet(viewsets.ModelViewSet):
    queryset = SupplierDocument.objects.select_related('supplier', 'uploaded_by').all()
    serializer_class = SupplierDocumentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['supplier', 'document_type']
    search_fields = ['supplier__name', 'title']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)


class SupplierPaymentViewSet(viewsets.ModelViewSet):
    queryset = SupplierPayment.objects.select_related('supplier', 'processed_by').all()
    serializer_class = SupplierPaymentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['supplier', 'status', 'payment_method']
    search_fields = ['payment_number', 'supplier__name', 'reference']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        payment = self.get_object()
        payment.status = 'completed'
        payment.processed_at = timezone.now()
        payment.processed_by = request.user
        payment.save()
        return Response({'status': 'processed'})


class SupplierNoteViewSet(viewsets.ModelViewSet):
    queryset = SupplierNote.objects.select_related('supplier', 'added_by').all()
    serializer_class = SupplierNoteSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['supplier', 'is_private']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(added_by=self.request.user)


class SupplierAgreementViewSet(viewsets.ModelViewSet):
    queryset = SupplierAgreement.objects.select_related('supplier', 'created_by').all()
    serializer_class = SupplierAgreementSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['supplier', 'status']
    search_fields = ['agreement_number', 'supplier__name', 'title']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        agreement = self.get_object()
        agreement.status = 'active'
        agreement.save()
        return Response({'status': 'activated'})
