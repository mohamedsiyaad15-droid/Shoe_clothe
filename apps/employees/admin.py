from django.contrib import admin
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import Employee, Attendance, Leave, LeaveBalance, Payroll, PerformanceReview


class AttendanceInline(admin.TabularInline):
    model = Attendance
    extra = 0


class LeaveInline(admin.TabularInline):
    model = Leave
    extra = 0


class EmployeeResource(resources.ModelResource):
    class Meta:
        model = Employee


@admin.register(Employee)
class EmployeeAdmin(ImportExportModelAdmin):
    resource_class = EmployeeResource
    list_display = ['employee_number', 'user', 'job_title', 'department', 'branch', 
                   'employment_type', 'status', 'total_salary', 'hire_date']
    list_filter = ['employment_type', 'status', 'department', 'branch', 'hire_date']
    search_fields = ['employee_number', 'user__username', 'user__first_name', 'user__last_name', 'job_title']
    inlines = [AttendanceInline, LeaveInline]
    readonly_fields = ['employee_number', 'total_salary', 'created_at', 'updated_at']


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'date', 'check_in', 'check_out', 'status', 'work_hours']
    list_filter = ['status', 'date']
    search_fields = ['employee__employee_number', 'employee__user__username']
    readonly_fields = ['created_at']


@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ['employee', 'leave_type', 'start_date', 'end_date', 'total_days', 'status', 'approved_at']
    list_filter = ['leave_type', 'status', 'start_date']
    search_fields = ['employee__employee_number', 'employee__user__username']
    readonly_fields = ['created_at', 'updated_at', 'approved_at']


@admin.register(LeaveBalance)
class LeaveBalanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'year', 'annual_leave', 'sick_leave', 'maternity_leave', 'paternity_leave']
    list_filter = ['year']
    search_fields = ['employee__employee_number']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = ['payroll_number', 'employee', 'pay_period_start', 'pay_period_end', 
                   'payment_date', 'total_earnings', 'total_deductions', 'net_pay', 'status']
    list_filter = ['status', 'payment_date', 'payment_method']
    search_fields = ['payroll_number', 'employee__employee_number']
    readonly_fields = ['payroll_number', 'total_earnings', 'total_deductions', 'net_pay', 
                      'created_at', 'updated_at', 'approved_at']


@admin.register(PerformanceReview)
class PerformanceReviewAdmin(admin.ModelAdmin):
    list_display = ['employee', 'review_period', 'review_date', 'overall_rating', 
                   'promotion_recommended', 'salary_increase_recommended']
    list_filter = ['review_date', 'promotion_recommended', 'salary_increase_recommended']
    search_fields = ['employee__employee_number', 'review_period']
    readonly_fields = ['created_at', 'updated_at']
