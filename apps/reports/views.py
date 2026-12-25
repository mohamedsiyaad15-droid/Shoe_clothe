from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Report, ScheduledReport
from .serializers import ReportSerializer, ScheduledReportSerializer


class ReportViewSet(viewsets.ModelViewSet):
    queryset = Report.objects.select_related('generated_by', 'branch').all()
    serializer_class = ReportSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['report_type', 'period', 'status', 'branch']
    search_fields = ['report_type']
    ordering_fields = ['created_at']
    ordering = ['-created_at']


class ScheduledReportViewSet(viewsets.ModelViewSet):
    queryset = ScheduledReport.objects.all()
    serializer_class = ScheduledReportSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name']
