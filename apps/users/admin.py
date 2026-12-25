from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import User, Role, Branch, Department, LoginHistory, ActivityLog, Permission


class UserResource(resources.ModelResource):
    class Meta:
        model = User


@admin.register(User)
class UserAdmin(BaseUserAdmin, ImportExportModelAdmin):
    resource_class = UserResource
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'branch', 'is_active', 'is_staff']
    list_filter = ['role', 'is_active', 'is_staff', 'branch', 'department']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'employee_id']
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone', 'profile_picture')}),
        ('Role & Department', {'fields': ('role', 'custom_role', 'branch', 'department', 'employee_id')}),
        ('Address', {'fields': ('address', 'city', 'country')}),
        ('Employment', {'fields': ('date_of_birth', 'hire_date', 'salary')}),
        ('Security', {'fields': ('is_two_factor_enabled', 'qr_code')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    readonly_fields = ['last_activity', 'created_at', 'updated_at']


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'city', 'country', 'phone', 'email', 'is_active']
    list_filter = ['is_active', 'country']
    search_fields = ['name', 'code', 'city']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'branch', 'description']
    list_filter = ['branch']
    search_fields = ['name', 'branch__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'ip_address', 'login_time', 'logout_time', 'status']
    list_filter = ['status', 'login_time']
    search_fields = ['user__username', 'ip_address']
    readonly_fields = ['login_time', 'logout_time']


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'model_name', 'object_id', 'ip_address', 'timestamp']
    list_filter = ['action', 'model_name', 'timestamp']
    search_fields = ['user__username', 'model_name', 'description']
    readonly_fields = ['timestamp']


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ['role', 'resource', 'action', 'granted']
    list_filter = ['role', 'resource', 'action', 'granted']
    search_fields = ['role__name']
