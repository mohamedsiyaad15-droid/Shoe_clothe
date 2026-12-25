from rest_framework import serializers
from .models import (Customer, CustomerAddress, LoyaltyTransaction, CreditTransaction,
                    CustomerNote, CustomerPreference, CustomerFeedback)


class CustomerAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerAddress
        fields = '__all__'


class LoyaltyTransactionSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)

    class Meta:
        model = LoyaltyTransaction
        fields = '__all__'
        read_only_fields = ['created_at']


class CreditTransactionSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)

    class Meta:
        model = CreditTransaction
        fields = '__all__'
        read_only_fields = ['balance_after', 'created_at']


class CustomerNoteSerializer(serializers.ModelSerializer):
    added_by_name = serializers.CharField(source='added_by.username', read_only=True)

    class Meta:
        model = CustomerNote
        fields = '__all__'
        read_only_fields = ['created_at']


class CustomerPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerPreference
        fields = '__all__'


class CustomerFeedbackSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    resolved_by_name = serializers.CharField(source='resolved_by.username', read_only=True)

    class Meta:
        model = CustomerFeedback
        fields = '__all__'
        read_only_fields = ['created_at', 'resolved_at']


class CustomerSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    available_credit = serializers.ReadOnlyField()
    addresses = CustomerAddressSerializer(many=True, read_only=True)
    loyalty_transactions = LoyaltyTransactionSerializer(many=True, read_only=True)
    credit_transactions = CreditTransactionSerializer(many=True, read_only=True)
    notes = CustomerNoteSerializer(source='customer_notes', many=True, read_only=True)
    preferences = CustomerPreferenceSerializer(read_only=True)

    class Meta:
        model = Customer
        fields = '__all__'
        read_only_fields = ['customer_number', 'total_purchases', 'created_at', 'updated_at']


class CustomerListSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    available_credit = serializers.ReadOnlyField()

    class Meta:
        model = Customer
        fields = ['id', 'customer_number', 'name', 'email', 'phone', 'membership_level',
                 'loyalty_points', 'current_balance', 'available_credit', 'status', 'branch_name']
