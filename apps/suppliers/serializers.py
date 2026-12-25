from rest_framework import serializers
from .models import (Supplier, SupplierContact, SupplierPerformance, SupplierDocument,
                    SupplierPayment, SupplierNote, SupplierAgreement)


class SupplierContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierContact
        fields = '__all__'


class SupplierPerformanceSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    on_time_delivery_rate = serializers.ReadOnlyField()

    class Meta:
        model = SupplierPerformance
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class SupplierDocumentSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    uploaded_by_name = serializers.CharField(source='uploaded_by.username', read_only=True)

    class Meta:
        model = SupplierDocument
        fields = '__all__'
        read_only_fields = ['created_at']


class SupplierPaymentSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.username', read_only=True)

    class Meta:
        model = SupplierPayment
        fields = '__all__'
        read_only_fields = ['created_at', 'processed_at']


class SupplierNoteSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    added_by_name = serializers.CharField(source='added_by.username', read_only=True)

    class Meta:
        model = SupplierNote
        fields = '__all__'
        read_only_fields = ['created_at']


class SupplierAgreementSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)

    class Meta:
        model = SupplierAgreement
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class SupplierSerializer(serializers.ModelSerializer):
    contacts = SupplierContactSerializer(many=True, read_only=True)
    performance = SupplierPerformanceSerializer(read_only=True)
    documents = SupplierDocumentSerializer(many=True, read_only=True)
    notes = SupplierNoteSerializer(source='supplier_notes', many=True, read_only=True)
    agreements = SupplierAgreementSerializer(many=True, read_only=True)

    class Meta:
        model = Supplier
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class SupplierListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ['id', 'name', 'code', 'contact_person', 'email', 'phone', 'city', 
                 'current_balance', 'is_active', 'created_at']
