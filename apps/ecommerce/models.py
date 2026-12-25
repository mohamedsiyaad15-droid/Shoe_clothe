from django.db import models
from django.core.validators import MinValueValidator
from apps.users.models import User
import uuid


class OnlineStore(models.Model):
    PLATFORM_CHOICES = [
        ('shopify', 'Shopify'),
        ('woocommerce', 'WooCommerce'),
        ('custom', 'Custom Website'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    platform = models.CharField(max_length=50, choices=PLATFORM_CHOICES, default='custom')
    store_url = models.URLField(blank=True)
    api_key = models.CharField(max_length=300, blank=True)
    api_secret = models.CharField(max_length=300, blank=True)
    is_active = models.BooleanField(default=True)
    auto_sync = models.BooleanField(default=False)
    sync_interval_minutes = models.PositiveIntegerField(default=15)
    last_sync_at = models.DateTimeField(blank=True, null=True)
    sync_products = models.BooleanField(default=True)
    sync_inventory = models.BooleanField(default=True)
    sync_orders = models.BooleanField(default=True)
    sync_customers = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_platform_display()})"


class OnlineOrder(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(OnlineStore, on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField(max_length=100)
    customer_name = models.CharField(max_length=200, blank=True)
    customer_email = models.EmailField(blank=True)
    customer_phone = models.CharField(max_length=30, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    shipping_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=10, default='USD')
    shipping_address = models.JSONField(default=dict, blank=True)
    billing_address = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True)
    external_id = models.CharField(max_length=200, blank=True, help_text='Order ID on the external platform')
    synced_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['store', 'order_number']

    def __str__(self):
        return f"{self.order_number} - {self.store.name}"


class OnlineOrderItem(models.Model):
    order = models.ForeignKey(OnlineOrder, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('products.Product', on_delete=models.SET_NULL, null=True, blank=True, related_name='online_order_items')
    external_product_id = models.CharField(max_length=200, blank=True)
    name = models.CharField(max_length=300)
    sku = models.CharField(max_length=100, blank=True)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return f"{self.name} x{self.quantity}"


class ProductSyncLog(models.Model):
    SYNC_TYPE_CHOICES = [
        ('products', 'Products'),
        ('inventory', 'Inventory'),
        ('orders', 'Orders'),
        ('customers', 'Customers'),
        ('full', 'Full Sync'),
    ]
    DIRECTION_CHOICES = [
        ('to_store', 'ERP to Online Store'),
        ('from_store', 'Online Store to ERP'),
        ('both', 'Bidirectional'),
    ]
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    store = models.ForeignKey(OnlineStore, on_delete=models.CASCADE, related_name='sync_logs')
    sync_type = models.CharField(max_length=20, choices=SYNC_TYPE_CHOICES, default='full')
    direction = models.CharField(max_length=20, choices=DIRECTION_CHOICES, default='both')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    message = models.TextField(blank=True)
    records_synced = models.PositiveIntegerField(default=0)
    triggered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.store.name} - {self.get_sync_type_display()} ({self.status})"
