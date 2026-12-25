from rest_framework import serializers
from .models import (Sale, SaleItem, Payment, HoldOrder, Refund, RefundItem,
                    Exchange, ExchangeItem, CashDrawer, CashDrawerTransaction)


class SaleItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)

    class Meta:
        model = SaleItem
        fields = '__all__'


class PaymentSerializer(serializers.ModelSerializer):
    processed_by_name = serializers.CharField(source='processed_by.username', read_only=True)

    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ['created_at']


class SaleSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    cashier_name = serializers.CharField(source='cashier.username', read_only=True)
    items = SaleItemSerializer(many=True, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = Sale
        fields = '__all__'
        read_only_fields = ['sale_number', 'created_at', 'updated_at']


class SaleListSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    cashier_name = serializers.CharField(source='cashier.username', read_only=True)

    class Meta:
        model = Sale
        fields = ['id', 'sale_number', 'branch_name', 'customer_name', 'cashier_name',
                 'total_amount', 'payment_method', 'status', 'created_at']


class HoldOrderSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    cashier_name = serializers.CharField(source='cashier.username', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)

    class Meta:
        model = HoldOrder
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class RefundItemSerializer(serializers.ModelSerializer):
    sale_item_product = serializers.CharField(source='sale_item.product.name', read_only=True)

    class Meta:
        model = RefundItem
        fields = '__all__'


class RefundSerializer(serializers.ModelSerializer):
    sale_number = serializers.CharField(source='sale.sale_number', read_only=True)
    requested_by_name = serializers.CharField(source='requested_by.username', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    items = RefundItemSerializer(many=True, read_only=True)

    class Meta:
        model = Refund
        fields = '__all__'
        read_only_fields = ['refund_number', 'created_at', 'approved_at', 'processed_at']


class ExchangeItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = ExchangeItem
        fields = '__all__'


class ExchangeSerializer(serializers.ModelSerializer):
    sale_number = serializers.CharField(source='sale.sale_number', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.username', read_only=True)
    items = ExchangeItemSerializer(many=True, read_only=True)

    class Meta:
        model = Exchange
        fields = '__all__'
        read_only_fields = ['exchange_number', 'created_at', 'completed_at']


class CashDrawerTransactionSerializer(serializers.ModelSerializer):
    drawer_number = serializers.CharField(source='drawer.drawer_number', read_only=True)
    performed_by_name = serializers.CharField(source='performed_by.username', read_only=True)

    class Meta:
        model = CashDrawerTransaction
        fields = '__all__'
        read_only_fields = ['created_at']


class CashDrawerSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    cashier_name = serializers.CharField(source='cashier.username', read_only=True)
    transactions = CashDrawerTransactionSerializer(many=True, read_only=True)

    class Meta:
        model = CashDrawer
        fields = '__all__'
        read_only_fields = ['opened_at', 'closed_at']
