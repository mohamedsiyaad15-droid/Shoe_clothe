from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import (Customer, CustomerAddress, LoyaltyTransaction, CreditTransaction,
                    CustomerNote, CustomerPreference, CustomerFeedback)
from .serializers import (CustomerSerializer, CustomerListSerializer, CustomerAddressSerializer,
                         LoyaltyTransactionSerializer, CreditTransactionSerializer, CustomerNoteSerializer,
                         CustomerPreferenceSerializer, CustomerFeedbackSerializer)


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.select_related('branch').prefetch_related('addresses', 'loyalty_transactions', 'credit_transactions').all()
    serializer_class = CustomerSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['membership_level', 'status', 'branch']
    search_fields = ['customer_number', 'name', 'email', 'phone']
    ordering_fields = ['name', 'created_at', 'loyalty_points']
    ordering = ['name']

    def get_serializer_class(self):
        if self.action == 'list':
            return CustomerListSerializer
        return CustomerSerializer

    @action(detail=True, methods=['post'])
    def add_loyalty_points(self, request, pk=None):
        customer = self.get_object()
        points = request.data.get('points', 0)
        reference = request.data.get('reference', '')
        
        LoyaltyTransaction.objects.create(
            customer=customer,
            transaction_type='earned',
            points=points,
            reference=reference,
            description=f'Points earned: {reference}'
        )
        
        customer.loyalty_points += points
        customer.save()
        
        # Update membership level based on points
        if customer.loyalty_points >= 10000:
            customer.membership_level = 'platinum'
        elif customer.loyalty_points >= 5000:
            customer.membership_level = 'gold'
        elif customer.loyalty_points >= 2000:
            customer.membership_level = 'silver'
        else:
            customer.membership_level = 'bronze'
        customer.save()
        
        return Response({'loyalty_points': customer.loyalty_points, 'membership_level': customer.membership_level})

    @action(detail=True, methods=['post'])
    def redeem_points(self, request, pk=None):
        customer = self.get_object()
        points = request.data.get('points', 0)
        
        if customer.loyalty_points < points:
            return Response({'error': 'Insufficient loyalty points'}, status=status.HTTP_400_BAD_REQUEST)
        
        LoyaltyTransaction.objects.create(
            customer=customer,
            transaction_type='redeemed',
            points=-points,
            reference=request.data.get('reference', ''),
            description=f'Points redeemed: {request.data.get("reference", "")}'
        )
        
        customer.loyalty_points -= points
        customer.save()
        
        return Response({'loyalty_points': customer.loyalty_points})

    @action(detail=True, methods=['post'])
    def add_credit(self, request, pk=None):
        customer = self.get_object()
        amount = request.data.get('amount', 0)
        
        customer.has_credit_account = True
        customer.current_balance += amount
        customer.save()
        
        CreditTransaction.objects.create(
            customer=customer,
            transaction_type='purchase',
            amount=amount,
            reference=request.data.get('reference', ''),
            description=request.data.get('description', ''),
            balance_after=customer.current_balance
        )
        
        return Response({'current_balance': customer.current_balance, 'available_credit': customer.available_credit})

    @action(detail=True, methods=['post'])
    def make_payment(self, request, pk=None):
        customer = self.get_object()
        amount = request.data.get('amount', 0)
        
        if customer.current_balance < amount:
            return Response({'error': 'Payment amount exceeds current balance'}, status=status.HTTP_400_BAD_REQUEST)
        
        customer.current_balance -= amount
        customer.save()
        
        CreditTransaction.objects.create(
            customer=customer,
            transaction_type='payment',
            amount=-amount,
            reference=request.data.get('reference', ''),
            description=request.data.get('description', ''),
            balance_after=customer.current_balance
        )
        
        return Response({'current_balance': customer.current_balance, 'available_credit': customer.available_credit})


class CustomerAddressViewSet(viewsets.ModelViewSet):
    queryset = CustomerAddress.objects.select_related('customer').all()
    serializer_class = CustomerAddressSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['customer', 'address_type', 'is_default']
    ordering_fields = ['customer', 'address_type']


class LoyaltyTransactionViewSet(viewsets.ModelViewSet):
    queryset = LoyaltyTransaction.objects.select_related('customer').all()
    serializer_class = LoyaltyTransactionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['customer', 'transaction_type']
    search_fields = ['reference']
    ordering_fields = ['created_at']
    ordering = ['-created_at']


class CreditTransactionViewSet(viewsets.ModelViewSet):
    queryset = CreditTransaction.objects.select_related('customer').all()
    serializer_class = CreditTransactionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['customer', 'transaction_type']
    search_fields = ['reference']
    ordering_fields = ['created_at']
    ordering = ['-created_at']


class CustomerNoteViewSet(viewsets.ModelViewSet):
    queryset = CustomerNote.objects.select_related('customer', 'added_by').all()
    serializer_class = CustomerNoteSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['customer', 'is_private']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        serializer.save(added_by=self.request.user)


class CustomerPreferenceViewSet(viewsets.ModelViewSet):
    queryset = CustomerPreference.objects.select_related('customer').all()
    serializer_class = CustomerPreferenceSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['customer__name']
    ordering_fields = ['customer']


class CustomerFeedbackViewSet(viewsets.ModelViewSet):
    queryset = CustomerFeedback.objects.select_related('customer', 'resolved_by').all()
    serializer_class = CustomerFeedbackSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['customer', 'rating', 'is_resolved', 'category']
    search_fields = ['customer__name', 'subject']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        feedback = self.get_object()
        feedback.is_resolved = True
        feedback.resolved_by = request.user
        feedback.resolved_at = timezone.now()
        feedback.resolution_notes = request.data.get('resolution_notes', '')
        feedback.save()
        return Response({'status': 'resolved'})
