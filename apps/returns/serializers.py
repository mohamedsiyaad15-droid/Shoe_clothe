from rest_framework import serializers
from .models import ProductReturn, WarrantyClaim


class ProductReturnSerializer(serializers.ModelSerializer):
    sale_number = serializers.CharField(source='sale.sale_number', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.username', read_only=True)

    class Meta:
        model = ProductReturn
        fields = '__all__'
        read_only_fields = ['return_number', 'created_at', 'approved_at', 'processed_at']


class WarrantyClaimSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    sale_number = serializers.CharField(source='sale.sale_number', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)

    class Meta:
        model = WarrantyClaim
        fields = '__all__'
        read_only_fields = ['claim_number', 'created_at', 'resolved_at']
