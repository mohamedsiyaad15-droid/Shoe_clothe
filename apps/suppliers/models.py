from django.db import models
from django.core.validators import MinValueValidator
from phonenumber_field.modelfields import PhoneNumberField
from apps.users.models import Branch, User
from apps.products.models import Supplier as ProductSupplier
import uuid


class Supplier(ProductSupplier):
    """Extended supplier model with additional ERP-specific fields"""
    
    class Meta:
        proxy = True
        verbose_name = 'Supplier'
        verbose_name_plural = 'Suppliers'


class SupplierContact(models.Model):
    CONTACT_TYPES = [
        ('sales', 'Sales'),
        ('accounts', 'Accounts'),
        ('logistics', 'Logistics'),
        ('general', 'General'),
    ]

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='contacts')
    contact_type = models.CharField(max_length=20, choices=CONTACT_TYPES)
    name = models.CharField(max_length=200)
    designation = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = PhoneNumberField(blank=True)
    mobile = PhoneNumberField(blank=True)
    is_primary = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_primary', 'contact_type', 'name']

    def __str__(self):
        return f"{self.supplier.name} - {self.name} ({self.contact_type})"


class SupplierPerformance(models.Model):
    supplier = models.OneToOneField(Supplier, on_delete=models.CASCADE, related_name='performance')
    total_orders = models.PositiveIntegerField(default=0)
    on_time_deliveries = models.PositiveIntegerField(default=0)
    late_deliveries = models.PositiveIntegerField(default=0)
    damaged_items = models.PositiveIntegerField(default=0)
    quality_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    delivery_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    overall_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    last_order_date = models.DateField(blank=True, null=True)
    total_purchase_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Supplier Performance'

    def __str__(self):
        return f"{self.supplier.name} - Performance"

    @property
    def on_time_delivery_rate(self):
        if self.total_orders > 0:
            return (self.on_time_deliveries / self.total_orders) * 100
        return 0


class SupplierDocument(models.Model):
    DOCUMENT_TYPES = [
        ('contract', 'Contract'),
        ('tax_certificate', 'Tax Certificate'),
        ('business_license', 'Business License'),
        ('insurance', 'Insurance'),
        ('other', 'Other'),
    ]

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES)
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='supplier_documents/')
    description = models.TextField(blank=True)
    expiry_date = models.DateField(blank=True, null=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.supplier.name} - {self.title}"


class SupplierPayment(models.Model):
    PAYMENT_METHODS = [
        ('bank_transfer', 'Bank Transfer'),
        ('check', 'Check'),
        ('cash', 'Cash'),
        ('credit', 'Credit'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='payments')
    payment_number = models.CharField(max_length=50, unique=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    processed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='supplier_payments')
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.payment_number} - {self.supplier.name} ({self.amount})"


class SupplierNote(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='supplier_notes')
    note = models.TextField()
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    is_private = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.supplier.name} - {self.created_at}"


class SupplierAgreement(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('terminated', 'Terminated'),
    ]

    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='agreements')
    agreement_number = models.CharField(max_length=50, unique=True)
    title = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField()
    payment_terms = models.CharField(max_length=200)
    delivery_terms = models.TextField(blank=True)
    minimum_order_quantity = models.PositiveIntegerField(blank=True, null=True)
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    file = models.FileField(upload_to='supplier_agreements/', blank=True, null=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.agreement_number} - {self.supplier.name}"
