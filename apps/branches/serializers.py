from rest_framework import serializers
from .models import Branch, BranchTransfer, BranchTransferItem, BranchExpense


class BranchTransferItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = BranchTransferItem
        fields = '__all__'


class BranchTransferSerializer(serializers.ModelSerializer):
    from_branch_name = serializers.CharField(source='from_branch.name', read_only=True)
    to_branch_name = serializers.CharField(source='to_branch.name', read_only=True)
    items = BranchTransferItemSerializer(many=True, read_only=True)

    class Meta:
        model = BranchTransfer
        fields = '__all__'
        read_only_fields = ['transfer_number', 'created_at', 'approved_at', 'received_at']


class BranchExpenseSerializer(serializers.ModelSerializer):
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)

    class Meta:
        model = BranchExpense
        fields = '__all__'
        read_only_fields = ['created_at']


class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Branch
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']
