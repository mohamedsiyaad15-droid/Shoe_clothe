from django.db import models
from apps.users.models import Branch, User
import uuid


class Report(models.Model):
    REPORT_TYPES = [
        ('sales', 'Sales Report'),
        ('inventory', 'Inventory Report'),
        ('purchase', 'Purchase Report'),
        ('customer', 'Customer Report'),
        ('supplier', 'Supplier Report'),
        ('financial', 'Financial Report'),
        ('tax', 'Tax Report'),
        ('employee', 'Employee Report'),
        ('profit_loss', 'Profit & Loss'),
        ('best_selling', 'Best Selling Products'),
        ('slow_moving', 'Slow Moving Products'),
        ('dead_stock', 'Dead Stock'),
    ]

    PERIOD_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
        ('custom', 'Custom'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('generating', 'Generating'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report_type = models.CharField(max_length=50, choices=REPORT_TYPES)
    period = models.CharField(max_length=20, choices=PERIOD_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, null=True, blank=True)
    file = models.FileField(upload_to='reports/', blank=True, null=True)
    parameters = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_report_type_display()} - {self.start_date} to {self.end_date}"


class ScheduledReport(models.Model):
    name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=50, choices=Report.REPORT_TYPES)
    period = models.CharField(max_length=20, choices=Report.PERIOD_CHOICES)
    schedule = models.CharField(max_length=100)  # cron-like expression
    recipients = models.JSONField(default=list)  # list of email addresses
    parameters = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    last_run = models.DateTimeField(blank=True, null=True)
    next_run = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
