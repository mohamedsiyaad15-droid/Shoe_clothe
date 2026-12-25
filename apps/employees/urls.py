from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (EmployeeViewSet, AttendanceViewSet, LeaveViewSet, LeaveBalanceViewSet,
                    PayrollViewSet, PerformanceReviewViewSet)

router = DefaultRouter()
router.register(r'employees', EmployeeViewSet)
router.register(r'attendance', AttendanceViewSet)
router.register(r'leaves', LeaveViewSet)
router.register(r'leave-balances', LeaveBalanceViewSet)
router.register(r'payrolls', PayrollViewSet)
router.register(r'performance-reviews', PerformanceReviewViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
