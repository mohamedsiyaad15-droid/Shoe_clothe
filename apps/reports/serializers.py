from rest_framework import serializers
from .models import Report, ScheduledReport


class ReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.CharField(source='generated_by.username', read_only=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True)

    class Meta:
        model = Report
        fields = '__all__'
        read_only_fields = ['created_at', 'completed_at']


class ScheduledReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduledReport
        fields = '__all__'
        read_only_fields = ['last_run', 'next_run', 'created_at']
