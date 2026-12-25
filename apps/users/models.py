from django.contrib.auth.models import AbstractUser
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField
import qrcode
from io import BytesIO
from django.core.files import File
from PIL import Image
import uuid


class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    permissions = models.JSONField(default=dict)  # Store permissions as JSON
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Branch(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    address = models.TextField()
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    phone = PhoneNumberField()
    email = models.EmailField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class Department(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='departments')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.branch.name}"


class User(AbstractUser):
    ROLE_CHOICES = [
        ('super_admin', 'Owner (All Branches)'),
        ('branch_manager', 'Branch Manager'),
        ('accountant', 'Accountant'),
        ('cashier', 'Cashier'),
        ('inventory_officer', 'Inventory Officer'),
        ('purchasing_officer', 'Purchasing Officer'),
        ('storekeeper', 'Storekeeper'),
        ('salesperson', 'Salesperson'),
        ('hr_officer', 'HR Officer'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, blank=True, null=True)
    custom_role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True)
    branch = models.ForeignKey(Branch, on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    phone = PhoneNumberField(blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    employee_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    date_of_birth = models.DateField(blank=True, null=True)
    hire_date = models.DateField(blank=True, null=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    is_two_factor_enabled = models.BooleanField(default=False)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)
    last_activity = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_full_name()} ({self.username})"

    def save(self, *args, **kwargs):
        if not self.employee_id:
            from django.utils import timezone
            self.employee_id = f"EMP{timezone.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:4].upper()}"
        super().save(*args, **kwargs)

    def generate_qr_code(self):
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        data = f"{self.id}|{self.username}|{self.email}"
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        file_name = f"qr_{self.username}.png"
        self.qr_code.save(file_name, File(buffer), save=False)
        buffer.close()
        self.save()


class LoginHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_history')
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    login_time = models.DateTimeField(auto_now_add=True)
    logout_time = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20, default='success')  # success, failed

    class Meta:
        ordering = ['-login_time']

    def __str__(self):
        return f"{self.user.username} - {self.login_time}"


class ActivityLog(models.Model):
    ACTION_CHOICES = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('view', 'View'),
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('export', 'Export'),
        ('import', 'Import'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='activity_logs')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100, blank=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user} - {self.action} - {self.model_name}"


class Permission(models.Model):
    RESOURCE_CHOICES = [
        ('dashboard', 'Dashboard'),
        ('products', 'Products'),
        ('inventory', 'Inventory'),
        ('sales', 'Sales'),
        ('customers', 'Customers'),
        ('suppliers', 'Suppliers'),
        ('purchasing', 'Purchasing'),
        ('accounting', 'Accounting'),
        ('employees', 'Employees'),
        ('reports', 'Reports'),
        ('marketing', 'Marketing'),
        ('returns', 'Returns'),
        ('branches', 'Branches'),
        ('settings', 'Settings'),
    ]

    ACTION_CHOICES = [
        ('view', 'View'),
        ('create', 'Create'),
        ('edit', 'Edit'),
        ('delete', 'Delete'),
        ('export', 'Export'),
        ('import', 'Import'),
        ('approve', 'Approve'),
    ]

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='role_permissions')
    resource = models.CharField(max_length=50, choices=RESOURCE_CHOICES)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    granted = models.BooleanField(default=True)

    class Meta:
        unique_together = ['role', 'resource', 'action']

    def __str__(self):
        return f"{self.role.name} - {self.resource} - {self.action}"
