from django.db import models
from apps.products.models import Product
import uuid


class Barcode(models.Model):
    BARCODE_TYPES = [
        ('ean13', 'EAN-13'),
        ('ean8', 'EAN-8'),
        ('upc_a', 'UPC-A'),
        ('upc_e', 'UPC-E'),
        ('code128', 'Code 128'),
        ('code39', 'Code 39'),
        ('qr', 'QR Code'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='barcodes')
    barcode_type = models.CharField(max_length=20, choices=BARCODE_TYPES)
    barcode_value = models.CharField(max_length=200, unique=True)
    is_primary = models.BooleanField(default=False)
    generated_image = models.ImageField(upload_to='barcodes/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_primary', 'barcode_type']

    def __str__(self):
        return f"{self.product.name} - {self.barcode_value}"


class LabelTemplate(models.Model):
    name = models.CharField(max_length=200)
    width = models.DecimalField(max_digits=6, decimal_places=2)  # in mm
    height = models.DecimalField(max_digits=6, decimal_places=2)  # in mm
    layout = models.JSONField(default=dict)  # store label layout configuration
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_default', 'name']

    def __str__(self):
        return self.name
