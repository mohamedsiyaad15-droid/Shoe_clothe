from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReportViewSet, ScheduledReportViewSet

router = DefaultRouter()
router.register(r'reports', ReportViewSet)
router.register(r'scheduled-reports', ScheduledReportViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
