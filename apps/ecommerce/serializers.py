from rest_framework import serializers
from .models import OnlineStore, OnlineOrder, OnlineOrderItem, ProductSyncLog


class OnlineStoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = OnlineStore
        fields = '__all__'
        extra_kwargs = {
            'api_key': {'write_only': True},
            'api_secret': {'write_only': True},
        }
        read_only_fields = ['last_sync_at', 'created_at', 'updated_at']


class OnlineOrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True, default='')

    class Meta:
        model = OnlineOrderItem
        fields = '__all__'


class OnlineOrderSerializer(serializers.ModelSerializer):
    items = OnlineOrderItemSerializer(many=True, read_only=True)
    store_name = serializers.CharField(source='store.name', read_only=True)

    class Meta:
        model = OnlineOrder
        fields = '__all__'


class OnlineOrderItemWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = OnlineOrderItem
        fields = ['product', 'external_product_id', 'name', 'sku', 'quantity', 'unit_price', 'total']


class ProductSyncLogSerializer(serializers.ModelSerializer):
    store_name = serializers.CharField(source='store.name', read_only=True)
    triggered_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ProductSyncLog
        fields = '__all__'

    def get_triggered_by_name(self, obj):
        if obj.triggered_by:
            return obj.triggered_by.get_full_name() or obj.triggered_by.username
        return ''
