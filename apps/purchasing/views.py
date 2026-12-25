from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import (PurchaseOrder, PurchaseOrderItem, GoodsReceipt, GoodsReceiptItem,
                    PurchaseReturn, PurchaseReturnItem, SupplierInvoice, ApprovalWorkflow)
from .serializers import (PurchaseOrderSerializer, PurchaseOrderListSerializer, PurchaseOrderItemSerializer,
                         GoodsReceiptSerializer, GoodsReceiptItemSerializer, PurchaseReturnSerializer,
                         PurchaseReturnItemSerializer, SupplierInvoiceSerializer, ApprovalWorkflowSerializer)


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.select_related('supplier', 'branch', 'warehouse', 'created_by', 'approved_by').prefetch_related('items', 'approval_workflow').all()
    serializer_class = PurchaseOrderSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'supplier', 'branch', 'warehouse']
    search_fields = ['order_number', 'supplier__name', 'reference']
    ordering_fields = ['order_date', 'expected_delivery_date', 'total_amount']
    ordering = ['-order_date']

    def get_serializer_class(self):
        if self.action == 'list':
            return PurchaseOrderListSerializer
        return PurchaseOrderSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def submit_for_approval(self, request, pk=None):
        po = self.get_object()
        po.status = 'pending_approval'
        po.save()
        return Response({'status': 'submitted'})

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        po = self.get_object()
        po.status = 'approved'
        po.approved_by = request.user
        po.approved_at = timezone.now()
        po.save()
        
        ApprovalWorkflow.objects.create(
            purchase_order=po,
            approver=request.user,
            status='approved',
            approved_at=timezone.now()
        )
        
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        po = self.get_object()
        po.status = 'rejected'
        po.approved_by = request.user
        po.approved_at = timezone.now()
        po.save()
        
        ApprovalWorkflow.objects.create(
            purchase_order=po,
            approver=request.user,
            status='rejected',
            comments=request.data.get('comments', ''),
            approved_at=timezone.now()
        )
        
        return Response({'status': 'rejected'})

    @action(detail=True, methods=['post'])
    def send_to_supplier(self, request, pk=None):
        po = self.get_object()
        if po.status != 'approved':
            return Response({'error': 'Purchase order must be approved first'}, status=status.HTTP_400_BAD_REQUEST)
        
        po.status = 'sent'
        po.save()
        return Response({'status': 'sent'})


class PurchaseOrderItemViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrderItem.objects.select_related('purchase_order', 'product').all()
    serializer_class = PurchaseOrderItemSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['purchase_order', 'product']
    ordering_fields = ['purchase_order', 'product']


class GoodsReceiptViewSet(viewsets.ModelViewSet):
    queryset = GoodsReceipt.objects.select_related('purchase_order', 'warehouse', 'received_by').prefetch_related('items').all()
    serializer_class = GoodsReceiptSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'warehouse', 'purchase_order']
    search_fields = ['receipt_number', 'purchase_order__order_number']
    ordering_fields = ['received_date']
    ordering = ['-received_date']

    def perform_create(self, serializer):
        serializer.save(received_by=self.request.user)

    @action(detail=True, methods=['post'])
    def post(self, request, pk=None):
        gr = self.get_object()
        gr.status = 'posted'
        gr.save()
        
        # Update inventory
        from apps.inventory.models import Stock, StockMovement
        for item in gr.items:
            stock, created = Stock.objects.get_or_create(
                product=item.product,
                warehouse=gr.warehouse,
                defaults={'quantity': 0}
            )
            stock.quantity += item.quantity
            stock.save()
            
            # Update PO item received quantity
            po_item = item.purchase_order_item
            po_item.quantity_received += item.quantity
            po_item.save()
            
            # Create stock movement
            StockMovement.objects.create(
                movement_type='in',
                product=item.product,
                warehouse=gr.warehouse,
                quantity=item.quantity,
                reference=gr.receipt_number,
                performed_by=request.user
            )
        
        # Check if PO is fully received
        po = gr.purchase_order
        all_received = all(item.quantity_received >= item.quantity for item in po.items.all())
        if all_received:
            po.status = 'received'
            po.actual_delivery_date = gr.received_date
            po.received_by = request.user
            po.save()
        else:
            po.status = 'partially_received'
            po.save()
        
        return Response({'status': 'posted'})


class GoodsReceiptItemViewSet(viewsets.ModelViewSet):
    queryset = GoodsReceiptItem.objects.select_related('goods_receipt', 'purchase_order_item', 'product').all()
    serializer_class = GoodsReceiptItemSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['goods_receipt', 'product']
    ordering_fields = ['goods_receipt', 'product']


class PurchaseReturnViewSet(viewsets.ModelViewSet):
    queryset = PurchaseReturn.objects.select_related('purchase_order', 'supplier', 'warehouse', 'approved_by').prefetch_related('items').all()
    serializer_class = PurchaseReturnSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'reason', 'supplier', 'warehouse']
    search_fields = ['return_number', 'purchase_order__order_number', 'supplier__name']
    ordering_fields = ['return_date']
    ordering = ['-return_date']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        pr = self.get_object()
        pr.status = 'approved'
        pr.approved_by = request.user
        pr.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        pr = self.get_object()
        if pr.status != 'approved':
            return Response({'error': 'Return must be approved first'}, status=status.HTTP_400_BAD_REQUEST)
        
        pr.status = 'completed'
        pr.save()
        
        # Update inventory
        from apps.inventory.models import Stock, StockMovement
        for item in pr.items:
            stock = Stock.objects.filter(product=item.product, warehouse=pr.warehouse).first()
            if stock:
                stock.quantity -= item.quantity
                stock.save()
                
                StockMovement.objects.create(
                    movement_type='return',
                    product=item.product,
                    warehouse=pr.warehouse,
                    quantity=item.quantity,
                    reference=pr.return_number,
                    performed_by=request.user
                )
        
        return Response({'status': 'completed'})


class PurchaseReturnItemViewSet(viewsets.ModelViewSet):
    queryset = PurchaseReturnItem.objects.select_related('purchase_return', 'product').all()
    serializer_class = PurchaseReturnItemSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['purchase_return', 'product']
    ordering_fields = ['purchase_return', 'product']


class SupplierInvoiceViewSet(viewsets.ModelViewSet):
    queryset = SupplierInvoice.objects.select_related('supplier', 'purchase_order').all()
    serializer_class = SupplierInvoiceSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'supplier']
    search_fields = ['invoice_number', 'supplier__name', 'purchase_order__order_number']
    ordering_fields = ['invoice_date', 'due_date']
    ordering = ['-invoice_date']

    @action(detail=True, methods=['post'])
    def make_payment(self, request, pk=None):
        invoice = self.get_object()
        amount = request.data.get('amount', 0)
        
        if amount > invoice.balance_amount:
            return Response({'error': 'Payment amount exceeds balance'}, status=status.HTTP_400_BAD_REQUEST)
        
        invoice.paid_amount += amount
        invoice.balance_amount -= amount
        
        if invoice.balance_amount == 0:
            invoice.status = 'paid'
        else:
            invoice.status = 'partially_paid'
        
        invoice.save()
        
        # Update supplier balance
        supplier = invoice.supplier
        supplier.current_balance -= amount
        supplier.save()
        
        return Response({'paid_amount': invoice.paid_amount, 'balance_amount': invoice.balance_amount})


class ApprovalWorkflowViewSet(viewsets.ModelViewSet):
    queryset = ApprovalWorkflow.objects.select_related('purchase_order', 'approver').all()
    serializer_class = ApprovalWorkflowSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'purchase_order', 'approver']
    search_fields = ['purchase_order__order_number', 'approver__username']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
