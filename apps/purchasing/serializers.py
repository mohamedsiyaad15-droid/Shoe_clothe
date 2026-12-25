from rest_framework import serializers
from .models import (PurchaseOrder, PurchaseOrderItem, GoodsReceipt, GoodsReceiptItem,
                    PurchaseReturn, PurchaseReturnItem, SupplierInvoice, ApprovalWorkflow)


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_sku = serializers.CharField(source='product.sku', read_only=True)

    class Meta:
        model = PurchaseOrderItem
        fields = '__all__'


class ApprovalWorkflowSerializer(serializers.ModelSerializer):
    approver_name = serializers.CharField(source='approver.username', read_only=True)

    class Meta:
        model = ApprovalWorkflow
        fields = '__all__'
        read_only_fields = ['created_at', 'approved_at']


class PurchaseOrderSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    received_by_name = serializers.CharField(source='received_by.username', read_only=True)
    items = PurchaseOrderItemSerializer(many=True, read_only=True)
    approval_workflow = ApprovalWorkflowSerializer(many=True, read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = '__all__'
        read_only_fields = ['order_number', 'created_at', 'updated_at', 'approved_at']


class PurchaseOrderListSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)

    class Meta:
        model = PurchaseOrder
        fields = ['id', 'order_number', 'supplier_name', 'branch_name', 'total_amount',
                 'status', 'priority', 'order_date', 'expected_delivery_date']


class GoodsReceiptItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    purchase_order_item_product = serializers.CharField(source='purchase_order_item.product.name', read_only=True)

    class Meta:
        model = GoodsReceiptItem
        fields = '__all__'


class GoodsReceiptSerializer(serializers.ModelSerializer):
    purchase_order_number = serializers.CharField(source='purchase_order.order_number', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    received_by_name = serializers.CharField(source='received_by.username', read_only=True)
    items = GoodsReceiptItemSerializer(many=True, read_only=True)

    class Meta:
        model = GoodsReceipt
        fields = '__all__'
        read_only_fields = ['receipt_number', 'created_at', 'updated_at']


class PurchaseReturnItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = PurchaseReturnItem
        fields = '__all__'


class PurchaseReturnSerializer(serializers.ModelSerializer):
    purchase_order_number = serializers.CharField(source='purchase_order.order_number', read_only=True)
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    items = PurchaseReturnItemSerializer(many=True, read_only=True)

    class Meta:
        model = PurchaseReturn
        fields = '__all__'
        read_only_fields = ['return_number', 'created_at', 'updated_at']


class SupplierInvoiceSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    purchase_order_number = serializers.CharField(source='purchase_order.order_number', read_only=True)
    is_overdue = serializers.ReadOnlyField()

    class Meta:
        model = SupplierInvoice
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at', 'is_overdue']


class ApprovalWorkflowSerializer(serializers.ModelSerializer):
    approver_name = serializers.CharField(source='approver.username', read_only=True)
    purchase_order_number = serializers.CharField(source='purchase_order.order_number', read_only=True)

    class Meta:
        model = ApprovalWorkflow
        fields = '__all__'
        read_only_fields = ['created_at', 'approved_at']
