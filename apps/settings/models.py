from django.db import models
from django.conf import settings


class CompanySettings(models.Model):
    """Singleton model holding company-wide configuration."""

    CURRENCY_CHOICES = [
        ('USD', 'US Dollar'),
        ('EUR', 'Euro'),
        ('GBP', 'British Pound'),
        ('PKR', 'Pakistani Rupee'),
        ('AED', 'UAE Dirham'),
        ('SAR', 'Saudi Riyal'),
    ]
    LANGUAGE_CHOICES = [
        ('en', 'English'),
        ('es', 'Spanish'),
        ('fr', 'French'),
        ('ar', 'Arabic'),
        ('ur', 'Urdu'),
    ]
    DATE_FORMAT_CHOICES = [
        ('MM/DD/YYYY', 'MM/DD/YYYY'),
        ('DD/MM/YYYY', 'DD/MM/YYYY'),
        ('YYYY-MM-DD', 'YYYY-MM-DD'),
    ]

    company_name = models.CharField(max_length=200, default='Shoe Garden Collection')
    tagline = models.CharField(max_length=200, blank=True)
    logo = models.ImageField(upload_to='company/', blank=True, null=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)

    currency = models.CharField(max_length=10, choices=CURRENCY_CHOICES, default='USD')
    currency_symbol = models.CharField(max_length=5, default='$')
    language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES, default='en')
    timezone = models.CharField(max_length=100, default='UTC')
    date_format = models.CharField(max_length=20, choices=DATE_FORMAT_CHOICES, default='MM/DD/YYYY')

    invoice_prefix = models.CharField(max_length=20, default='INV-')
    receipt_prefix = models.CharField(max_length=20, default='RCP-')
    receipt_footer = models.CharField(max_length=300, blank=True, default='Thank you for shopping with us!')
    tax_inclusive_pricing = models.BooleanField(default=False)

    low_stock_alert_threshold = models.PositiveIntegerField(default=10)
    session_timeout_minutes = models.PositiveIntegerField(default=30)
    enable_two_factor_auth = models.BooleanField(default=False)
    enable_offline_mode = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Company Settings'
        verbose_name_plural = 'Company Settings'

    def __str__(self):
        return self.company_name

    def save(self, *args, **kwargs):
        # Enforce singleton
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class TaxRate(models.Model):
    name = models.CharField(max_length=100)
    rate = models.DecimalField(max_digits=5, decimal_places=2)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    applies_to = models.CharField(max_length=100, blank=True, help_text='e.g. All Products, Clothing, Accessories')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.rate}%)"


class InvoiceTemplate(models.Model):
    name = models.CharField(max_length=100)
    is_default = models.BooleanField(default=False)
    header_text = models.TextField(blank=True)
    footer_text = models.TextField(blank=True)
    terms_and_conditions = models.TextField(blank=True)
    show_company_details = models.BooleanField(default=True)
    show_customer_details = models.BooleanField(default=True)
    show_tax_details = models.BooleanField(default=True)
    show_barcode = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_default', 'name']

    def __str__(self):
        return self.name


class ReceiptTemplate(models.Model):
    PAPER_WIDTH_CHOICES = [
        ('80mm', '80mm'),
        ('58mm', '58mm'),
        ('A4', 'A4'),
    ]

    name = models.CharField(max_length=100)
    is_default = models.BooleanField(default=False)
    paper_width = models.CharField(max_length=10, choices=PAPER_WIDTH_CHOICES, default='80mm')
    show_logo = models.BooleanField(default=True)
    show_customer = models.BooleanField(default=True)
    show_tax = models.BooleanField(default=True)
    show_barcode = models.BooleanField(default=True)
    footer_text = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_default', 'name']

    def __str__(self):
        return self.name


class EmailSettings(models.Model):
    enabled = models.BooleanField(default=False)
    smtp_host = models.CharField(max_length=200, blank=True)
    smtp_port = models.PositiveIntegerField(default=587)
    use_tls = models.BooleanField(default=True)
    username = models.CharField(max_length=200, blank=True)
    password = models.CharField(max_length=200, blank=True)
    from_email = models.EmailField(blank=True)
    from_name = models.CharField(max_length=100, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Email Settings'
        verbose_name_plural = 'Email Settings'

    def __str__(self):
        return self.smtp_host or 'Email Settings'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class SMSSettings(models.Model):
    PROVIDER_CHOICES = [
        ('twilio', 'Twilio'),
        ('nexmo', 'Nexmo/Vonage'),
        ('custom', 'Custom Gateway'),
    ]

    enabled = models.BooleanField(default=False)
    provider = models.CharField(max_length=50, choices=PROVIDER_CHOICES, default='twilio')
    api_key = models.CharField(max_length=200, blank=True)
    api_secret = models.CharField(max_length=200, blank=True)
    sender_id = models.CharField(max_length=50, blank=True)
    gateway_url = models.URLField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'SMS Settings'
        verbose_name_plural = 'SMS Settings'

    def __str__(self):
        return self.get_provider_display()

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class BackupLog(models.Model):
    BACKUP_TYPE_CHOICES = [
        ('manual', 'Manual'),
        ('scheduled', 'Scheduled'),
    ]
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('in_progress', 'In Progress'),
    ]

    backup_type = models.CharField(max_length=20, choices=BACKUP_TYPE_CHOICES, default='manual')
    file_name = models.CharField(max_length=300, blank=True)
    file_path = models.CharField(max_length=500, blank=True)
    file_size = models.BigIntegerField(default=0, help_text='Size in bytes')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    error_message = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def created_by_name(self):
        if self.created_by:
            return self.created_by.get_full_name() or self.created_by.username
        return ''

    def __str__(self):
        return f"{self.get_backup_type_display()} backup - {self.created_at:%Y-%m-%d %H:%M}"
