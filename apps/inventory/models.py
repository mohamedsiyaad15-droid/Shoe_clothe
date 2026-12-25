from django.db import models
from django.core.validators import MinValueValidator
from apps.users.models import Branch, User
from apps.products.models import Product
import uuid


class Warehouse(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='warehouses')
    address = models.TextField()
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='managed_warehouses')
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    capacity = models.PositiveIntegerField(help_text='Maximum storage capacity in sq ft')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ['name', 'branch']

    def __str__(self):
        return f"{self.name} ({self.code}) - {self.branch.name}"


class WarehouseLocation(models.Model):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='locations')
    zone = models.CharField(max_length=50)
    aisle = models.CharField(max_length=50)
    shelf = models.CharField(max_length=50)
    bin = models.CharField(max_length=50, blank=True)
    description = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['warehouse', 'zone', 'aisle', 'shelf', 'bin']
        unique_together = ['warehouse', 'zone', 'aisle', 'shelf', 'bin']

    def __str__(self):
        location = f"{self.zone}-{self.aisle}-{self.shelf}"
        if self.bin:
            location += f"-{self.bin}"
        return f"{self.warehouse.name}: {location}"


class Stock(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stocks')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='stocks')
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    reserved_quantity = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    batch_number = models.CharField(max_length=100, blank=True)
    expiry_date = models.DateField(blank=True, null=True)
    manufacturing_date = models.DateField(blank=True, null=True)
    cost_per_unit = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    last_counted = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['product', 'warehouse']
        unique_together = ['product', 'warehouse', 'batch_number']

    def __str__(self):
        return f"{self.product.name} - {self.warehouse.name}: {self.quantity}"

    @property
    def available_quantity(self):
        return self.quantity - self.reserved_quantity


class StockMovement(models.Model):
    MOVEMENT_TYPES = [
        ('in', 'Stock In'),
        ('out', 'Stock Out'),
        ('transfer', 'Transfer'),
        ('adjustment', 'Adjustment'),
        ('return', 'Return'),
        ('damage', 'Damage'),
        ('loss', 'Loss'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_movements')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='stock_movements')
    quantity = models.IntegerField(validators=[MinValueValidator(0)])
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='stock_movements')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product.name} ({self.quantity})"


class StockTransfer(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_transit', 'In Transit'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transfer_number = models.CharField(max_length=50, unique=True)
    from_warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='transfers_out')
    to_warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='transfers_in')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    requested_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='requested_transfers')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_transfers')
    notes = models.TextField(blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(blank=True, null=True)
    shipped_at = models.DateTimeField(blank=True, null=True)
    received_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-requested_at']

    def __str__(self):
        return f"{self.transfer_number} - {self.from_warehouse.name} to {self.to_warehouse.name}"


class StockTransferItem(models.Model):
    transfer = models.ForeignKey(StockTransfer, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    quantity_received = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['transfer', 'product']

    def __str__(self):
        return f"{self.transfer.transfer_number} - {self.product.name} ({self.quantity})"


class StockAdjustment(models.Model):
    ADJUSTMENT_TYPES = [
        ('addition', 'Addition'),
        ('deduction', 'Deduction'),
        ('correction', 'Correction'),
    ]

    REASON_CHOICES = [
        ('damage', 'Damage'),
        ('theft', 'Theft'),
        ('loss', 'Loss'),
        ('expiry', 'Expiry'),
        ('count_correction', 'Count Correction'),
        ('system_error', 'System Error'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    adjustment_number = models.CharField(max_length=50, unique=True)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='adjustments')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    adjustment_type = models.CharField(max_length=20, choices=ADJUSTMENT_TYPES)
    reason = models.CharField(max_length=50, choices=REASON_CHOICES)
    previous_quantity = models.PositiveIntegerField()
    new_quantity = models.PositiveIntegerField()
    difference = models.IntegerField()
    cost_impact = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    notes = models.TextField(blank=True)
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='stock_adjustments')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_adjustments')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.adjustment_number} - {self.product.name} ({self.adjustment_type})"


class PhysicalCount(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    count_number = models.CharField(max_length=50, unique=True)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='physical_counts')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    scheduled_date = models.DateField()
    started_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    supervised_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='supervised_counts')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-scheduled_date']

    def __str__(self):
        return f"{self.count_number} - {self.warehouse.name}"


class PhysicalCountItem(models.Model):
    count = models.ForeignKey(PhysicalCount, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    location = models.ForeignKey(WarehouseLocation, on_delete=models.SET_NULL, null=True, blank=True)
    system_quantity = models.PositiveIntegerField()
    counted_quantity = models.PositiveIntegerField()
    variance = models.IntegerField()
    counted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='counted_items')
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['count', 'product']

    def __str__(self):
        return f"{self.count.count_number} - {self.product.name}"


class LowStockAlert(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('ordered', 'Ordered'),
        ('resolved', 'Resolved'),
        ('ignored', 'Ignored'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='low_stock_alerts')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='low_stock_alerts')
    current_quantity = models.PositiveIntegerField()
    minimum_quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notified_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-notified_at']

    def __str__(self):
        return f"{self.product.name} - {self.warehouse.name}: {self.current_quantity}"


class OverstockAlert(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('promotion', 'Promotion'),
        ('transfer', 'Transfer'),
        ('resolved', 'Resolved'),
        ('ignored', 'Ignored'),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='overstock_alerts')
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name='overstock_alerts')
    current_quantity = models.PositiveIntegerField()
    maximum_quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notified_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-notified_at']

    def __str__(self):
        return f"{self.product.name} - {self.warehouse.name}: {self.current_quantity}"
