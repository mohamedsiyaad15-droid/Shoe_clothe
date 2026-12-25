from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import Employee, Attendance, Leave, LeaveBalance, Payroll, PerformanceReview
from .serializers import (EmployeeSerializer, AttendanceSerializer, LeaveSerializer, 
                         LeaveBalanceSerializer, PayrollSerializer, PerformanceReviewSerializer)


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related('user', 'department', 'branch').all()
    serializer_class = EmployeeSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employment_type', 'status', 'department', 'branch']
    search_fields = ['employee_number', 'user__username', 'user__first_name', 'user__last_name', 'job_title']
    ordering_fields = ['employee_number', 'hire_date']
    ordering = ['employee_number']


class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.select_related('employee__user').all()
    serializer_class = AttendanceSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'status', 'date']
    search_fields = ['employee__employee_number', 'employee__user__username']
    ordering_fields = ['date']
    ordering = ['-date']

    @action(detail=False, methods=['post'])
    def check_in(self, request):
        employee = request.user.employee_profile
        today = timezone.now().date()
        
        attendance, created = Attendance.objects.get_or_create(
            employee=employee,
            date=today,
            defaults={
                'check_in': timezone.now().time(),
                'status': 'present'
            }
        )
        
        if not created:
            attendance.check_in = timezone.now().time()
            attendance.status = 'present'
            attendance.save()
        
        return Response({'status': 'checked_in', 'check_in': attendance.check_in})

    @action(detail=False, methods=['post'])
    def check_out(self, request):
        employee = request.user.employee_profile
        today = timezone.now().date()
        
        try:
            attendance = Attendance.objects.get(employee=employee, date=today)
            attendance.check_out = timezone.now().time()
            
            # Calculate work hours
            if attendance.check_in:
                from datetime import datetime, time
                today_datetime = datetime.combine(today, attendance.check_out)
                checkin_datetime = datetime.combine(today, attendance.check_in)
                work_hours = (today_datetime - checkin_datetime).total_seconds() / 3600
                attendance.work_hours = round(work_hours, 2)
            
            attendance.save()
            return Response({'status': 'checked_out', 'work_hours': attendance.work_hours})
        except Attendance.DoesNotExist:
            return Response({'error': 'No check-in found for today'}, status=status.HTTP_400_BAD_REQUEST)


class LeaveViewSet(viewsets.ModelViewSet):
    queryset = Leave.objects.select_related('employee__user', 'approved_by').all()
    serializer_class = LeaveSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'leave_type', 'status']
    search_fields = ['employee__employee_number', 'employee__user__username']
    ordering_fields = ['start_date', 'created_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        leave = self.get_object()
        leave.status = 'approved'
        leave.approved_by = request.user
        leave.approved_at = timezone.now()
        leave.save()
        
        # Update leave balance
        balance, _ = LeaveBalance.objects.get_or_create(
            employee=leave.employee,
            year=leave.start_date.year
        )
        
        if leave.leave_type == 'annual':
            balance.annual_leave -= leave.total_days
        elif leave.leave_type == 'sick':
            balance.sick_leave -= leave.total_days
        elif leave.leave_type == 'maternity':
            balance.maternity_leave -= leave.total_days
        elif leave.leave_type == 'paternity':
            balance.paternity_leave -= leave.total_days
        balance.save()
        
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        leave = self.get_object()
        leave.status = 'rejected'
        leave.rejection_reason = request.data.get('rejection_reason', '')
        leave.save()
        return Response({'status': 'rejected'})


class LeaveBalanceViewSet(viewsets.ModelViewSet):
    queryset = LeaveBalance.objects.select_related('employee__user').all()
    serializer_class = LeaveBalanceSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'year']
    search_fields = ['employee__employee_number']
    ordering_fields = ['year']


class PayrollViewSet(viewsets.ModelViewSet):
    queryset = Payroll.objects.select_related('employee__user', 'approved_by').all()
    serializer_class = PayrollSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'status', 'payment_date']
    search_fields = ['payroll_number', 'employee__employee_number']
    ordering_fields = ['payment_date']
    ordering = ['-payment_date']

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        payroll = self.get_object()
        payroll.status = 'approved'
        payroll.approved_by = request.user
        payroll.approved_at = timezone.now()
        payroll.save()
        return Response({'status': 'approved'})

    @action(detail=True, methods=['post'])
    def mark_paid(self, request, pk=None):
        payroll = self.get_object()
        if payroll.status != 'approved':
            return Response({'error': 'Payroll must be approved first'}, status=status.HTTP_400_BAD_REQUEST)
        
        payroll.status = 'paid'
        payroll.payment_reference = request.data.get('payment_reference', '')
        payroll.save()
        return Response({'status': 'paid'})


class PerformanceReviewViewSet(viewsets.ModelViewSet):
    queryset = PerformanceReview.objects.select_related('employee__user', 'reviewer').all()
    serializer_class = PerformanceReviewSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['employee', 'review_date']
    search_fields = ['employee__employee_number', 'review_period']
    ordering_fields = ['review_date']
    ordering = ['-review_date']
