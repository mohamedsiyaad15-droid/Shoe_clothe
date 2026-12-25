from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import Branch, BranchTransfer, BranchTransferItem, BranchExpense
from .serializers import (BranchSerializer, BranchTransferSerializer, BranchTransferItemSerializer,
                         BranchExpenseSerializer)


class BranchViewSet(viewsets.ModelViewSet):
    queryset = Branch.objects.all()
    serializer_class = BranchSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'country']
    search_fields = ['name', 'code', 'city']
    ordering_fields = ['name']
    ordering = ['name']


class BranchTransferViewSet(viewsets.ModelViewSet):
    queryset = BranchTransfer.objects.select_related('from_branch', 'to_branch').prefetch_related('items').all()
    serializer_class = BranchTransferSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'from_branch', 'to_branch']
    search_fields = ['transfer_number', 'from_branch__name', 'to_branch__name']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        transfer = self.get_object()
        transfer.status = 'approved'
        transfer.approved_at = timezone.now()
        transfer.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def receive(self, request, pk=None):
        transfer = self.get_object()
        transfer.status = 'received'
        transfer.received_at = timezone.now()
        transfer.save()
        return Response({'status': 'received'})


class BranchTransferItemViewSet(viewsets.ModelViewSet):
    queryset = BranchTransferItem.objects.select_related('transfer', 'product').all()
    serializer_class = BranchTransferItemSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['transfer', 'product']
    ordering_fields = ['transfer', 'product']


class BranchExpenseViewSet(viewsets.ModelViewSet):
    queryset = BranchExpense.objects.select_related('branch', 'approved_by').all()
    serializer_class = BranchExpenseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['branch', 'category']
    search_fields = ['branch__name', 'description']
    ordering_fields = ['expense_date']
    ordering = ['-expense_date']
