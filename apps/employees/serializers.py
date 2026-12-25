from rest_framework import serializers
from .models import Employee, Attendance, Leave, LeaveBalance, Payroll, PerformanceReview


class EmployeeSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)
    total_salary = serializers.ReadOnlyField()

    class Meta:
        model = Employee
        fields = '__all__'
        read_only_fields = ['employee_number', 'total_salary', 'created_at', 'updated_at']


class AttendanceSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.user.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)

    class Meta:
        model = Attendance
        fields = '__all__'
        read_only_fields = ['created_at']


class LeaveSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.user.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)

    class Meta:
        model = Leave
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at', 'approved_at']


class LeaveBalanceSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.user.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)

    class Meta:
        model = LeaveBalance
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class PayrollSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.user.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)
    total_earnings = serializers.ReadOnlyField()
    total_deductions = serializers.ReadOnlyField()
    net_pay = serializers.ReadOnlyField()

    class Meta:
        model = Payroll
        fields = '__all__'
        read_only_fields = ['payroll_number', 'total_earnings', 'total_deductions', 'net_pay', 
                          'created_at', 'updated_at', 'approved_at']


class PerformanceReviewSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.user.get_full_name', read_only=True)
    employee_number = serializers.CharField(source='employee.employee_number', read_only=True)
    reviewer_name = serializers.CharField(source='reviewer.username', read_only=True)

    class Meta:
        model = PerformanceReview
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']
