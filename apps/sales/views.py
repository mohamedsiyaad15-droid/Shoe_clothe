from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db import models
from datetime import timedelta
from .models import (Sale, SaleItem, Payment, HoldOrder, Refund, RefundItem,
                    Exchange, ExchangeItem, CashDrawer, CashDrawerTransaction)
from .serializers import (SaleSerializer, SaleListSerializer, SaleItemSerializer, PaymentSerializer,
                         HoldOrderSerializer, RefundSerializer, RefundItemSerializer,
                         ExchangeSerializer, ExchangeItemSerializer, CashDrawerSerializer,
                         CashDrawerTransactionSerializer)


class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.select_related('branch', 'customer', 'cashier').prefetch_related('items', 'payments').all()
    serializer_class = SaleSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'payment_method', 'branch', 'customer', 'cashier']
    search_fields = ['sale_number', 'customer__name', 'cashier__username']
    ordering_fields = ['created_at', 'total_amount']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return SaleListSerializer
        return SaleSerializer

    def perform_create(self, serializer):
        serializer.save(cashier=self.request.user)

    @action(detail=False, methods=['post'])
    def checkout(self, request):
        """
        POS checkout. Payload:
        {
          "items": [{"product": "<uuid>", "quantity": 1}],
          "payment_method": "cash",
          "customer": "<uuid or null>",
          "branch": "<uuid or null>",
          "discount_amount": "0.00"   (optional)
        }
        """
        from decimal import Decimal
        from django.db import transaction
        from apps.products.models import Product
        from apps.inventory.models import Stock
        from apps.users.models import Branch

        data = request.data
        items = data.get('items') or []
        if not items:
            return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)

        branch = None
        if data.get('branch'):
            branch = Branch.objects.filter(pk=data['branch']).first()
        if branch is None:
            branch = getattr(request.user, 'branch', None) or Branch.objects.first()
        if branch is None:
            return Response({'error': 'No branch configured'}, status=status.HTTP_400_BAD_REQUEST)

        customer = None
        if data.get('customer'):
            from apps.customers.models import Customer
            customer = Customer.objects.filter(pk=data['customer']).first()

        payment_method = data.get('payment_method', 'cash')
        extra_discount = Decimal(str(data.get('discount_amount', '0') or '0'))
        is_gift = bool(data.get('is_gift_receipt'))
        amount_received = Decimal(str(data.get('amount_received', '0') or '0'))

        try:
            with transaction.atomic():
                sale = Sale.objects.create(
                    branch=branch, customer=customer, cashier=request.user,
                    payment_method=payment_method,
                    subtotal=Decimal('0'), discount_amount=Decimal('0'),
                    tax_amount=Decimal('0'), total_amount=Decimal('0'),
                    paid_amount=Decimal('0'),
                )
                subtotal = Decimal('0')
                discount_total = Decimal('0')
                tax_total = Decimal('0')

                for entry in items:
                    product = Product.objects.select_for_update().get(pk=entry['product'])
                    qty = int(entry.get('quantity', 1))
                    if qty < 1:
                        continue
                    if product.stock_quantity < qty:
                        return Response(
                            {'error': f'Insufficient stock for {product.name} (available: {product.stock_quantity})'},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    unit = product.discounted_price
                    disc = (unit * qty * product.discount_percentage / 100).quantize(Decimal('0.01'))
                    line_sub = unit * qty
                    tax = (line_sub * product.tax_percentage / 100).quantize(Decimal('0.01'))
                    SaleItem.objects.create(
                        sale=sale, product=product, quantity=qty, unit_price=unit,
                        discount_percentage=product.discount_percentage,
                        discount_amount=disc, tax_percentage=product.tax_percentage,
                        tax_amount=tax, subtotal=line_sub, total=line_sub - disc + tax,
                    )
                    product.stock_quantity -= qty
                    product.save(update_fields=['stock_quantity', 'updated_at'])
                    Stock.objects.filter(product=product, warehouse__branch=branch).update(
                        quantity=models.F('quantity') - qty
                    )
                    subtotal += line_sub
                    discount_total += disc
                    tax_total += tax

                total = subtotal - discount_total - extra_discount + tax_total
                sale.subtotal = subtotal
                sale.discount_amount = discount_total + extra_discount
                sale.tax_amount = tax_total
                sale.total_amount = total
                sale.paid_amount = total
                sale.is_gift_receipt = is_gift
                sale.change_amount = max(Decimal('0'), amount_received - total) if payment_method == 'cash' and amount_received > 0 else Decimal('0')
                sale.save()

                Payment.objects.create(
                    sale=sale, payment_type='full', amount=total,
                    payment_method=payment_method, processed_by=request.user,
                )

                if customer:
                    customer.total_purchases += total
                    customer.loyalty_points += int(total / 100)
                    customer.save(update_fields=['total_purchases', 'loyalty_points'])
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_400_BAD_REQUEST)

        return Response(SaleSerializer(sale).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def today_sales(self, request):
        today = timezone.now().date()
        today_sales = self.queryset.filter(created_at__date=today)
        serializer = self.get_serializer(today_sales, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def daily_summary(self, request):
        from django.db.models import Sum, Count
        today = timezone.now().date()
        
        summary = self.queryset.filter(
            created_at__date=today,
            status='completed'
        ).aggregate(
            total_sales=Sum('total_amount'),
            total_count=Count('id'),
            avg_sale=Sum('total_amount') / Count('id')
        )
        
        return Response(summary)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        sale = self.get_object()
        if sale.status != 'completed':
            return Response({'error': 'Only completed sales can be cancelled'}, status=status.HTTP_400_BAD_REQUEST)
        
        sale.status = 'cancelled'
        sale.save()
        
        # Restore stock
        for item in sale.items:
            product = item.product
            product.stock_quantity += item.quantity
            product.save()
        
        return Response({'status': 'cancelled'})


class SaleItemViewSet(viewsets.ModelViewSet):
    queryset = SaleItem.objects.select_related('sale', 'product').all()
    serializer_class = SaleItemSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['sale', 'product']
    ordering_fields = ['sale', 'product']


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related('sale', 'processed_by').all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['sale', 'payment_type', 'payment_method']
    search_fields = ['payment_reference']
    ordering_fields = ['created_at']
    ordering = ['-created_at']


class HoldOrderViewSet(viewsets.ModelViewSet):
    queryset = HoldOrder.objects.select_related('branch', 'cashier', 'customer').all()
    serializer_class = HoldOrderSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['branch', 'cashier', 'customer']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(
            cashier=self.request.user,
            expires_at=timezone.now() + timedelta(hours=24)
        )

    @action(detail=True, methods=['post'])
    def convert_to_sale(self, request, pk=None):
        hold_order = self.get_object()
        
        # Create sale from hold order
        sale_data = {
            'branch': hold_order.branch.id,
            'customer': hold_order.customer.id if hold_order.customer else None,
            'items': hold_order.items,
            'subtotal': hold_order.subtotal,
            'total_amount': hold_order.subtotal,
            'paid_amount': hold_order.subtotal,
            'payment_method': 'cash',
            'status': 'completed'
        }
        
        hold_order.delete()
        return Response({'status': 'converted'})


class RefundViewSet(viewsets.ModelViewSet):
    queryset = Refund.objects.select_related('sale', 'requested_by', 'approved_by').prefetch_related('items').all()
    serializer_class = RefundSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'reason', 'sale']
    search_fields = ['refund_number', 'sale__sale_number']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        refund = self.get_object()
        refund.status = 'approved'
        refund.approved_by = request.user
        refund.approved_at = timezone.now()
        refund.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        refund = self.get_object()
        if refund.status != 'approved':
            return Response({'error': 'Refund must be approved first'}, status=status.HTTP_400_BAD_REQUEST)
        
        refund.status = 'processed'
        refund.processed_at = timezone.now()
        refund.save()
        
        # Update sale status
        if refund.sale.status == 'completed':
            refund.sale.status = 'refunded'
            refund.sale.save()
        
        return Response({'status': 'processed'})


class RefundItemViewSet(viewsets.ModelViewSet):
    queryset = RefundItem.objects.select_related('refund', 'sale_item').all()
    serializer_class = RefundItemSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['refund', 'sale_item']
    ordering_fields = ['refund', 'sale_item']


class ExchangeViewSet(viewsets.ModelViewSet):
    queryset = Exchange.objects.select_related('sale', 'processed_by').prefetch_related('items').all()
    serializer_class = ExchangeSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'sale']
    search_fields = ['exchange_number', 'sale__sale_number']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        exchange = self.get_object()
        exchange.status = 'completed'
        exchange.completed_at = timezone.now()
        exchange.save()
        return Response({'status': 'completed'})


class ExchangeItemViewSet(viewsets.ModelViewSet):
    queryset = ExchangeItem.objects.select_related('exchange', 'product').all()
    serializer_class = ExchangeItemSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['exchange', 'item_type', 'product']
    ordering_fields = ['exchange', 'item_type']


class CashDrawerViewSet(viewsets.ModelViewSet):
    queryset = CashDrawer.objects.select_related('branch', 'cashier').prefetch_related('transactions').all()
    serializer_class = CashDrawerSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'branch', 'cashier']
    search_fields = ['drawer_number']
    ordering_fields = ['opened_at']
    ordering = ['-opened_at']

    @action(detail=True, methods=['post'])
    def open(self, request, pk=None):
        drawer = self.get_object()
        if drawer.status == 'open':
            return Response({'error': 'Drawer is already open'}, status=status.HTTP_400_BAD_REQUEST)
        
        drawer.status = 'open'
        drawer.opened_at = timezone.now()
        drawer.save()
        return Response({'status': 'opened'})

    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        drawer = self.get_object()
        if drawer.status != 'open':
            return Response({'error': 'Drawer is not open'}, status=status.HTTP_400_BAD_REQUEST)
        
        drawer.status = 'closed'
        drawer.closed_at = timezone.now()
        drawer.closing_amount = drawer.current_amount
        drawer.save()
        return Response({'status': 'closed'})


class CashDrawerTransactionViewSet(viewsets.ModelViewSet):
    queryset = CashDrawerTransaction.objects.select_related('drawer', 'performed_by').all()
    serializer_class = CashDrawerTransactionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['drawer', 'transaction_type']
    search_fields = ['reference']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
