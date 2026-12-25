from rest_framework import serializers
from .models import Barcode, LabelTemplate


class BarcodeSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = Barcode
        fields = '__all__'
        read_only_fields = ['created_at']


class LabelTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabelTemplate
        fields = '__all__'
        read_only_fields = ['created_at']
