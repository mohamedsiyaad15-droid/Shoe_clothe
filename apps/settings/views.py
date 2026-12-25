from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import (CompanySettings, TaxRate, InvoiceTemplate, ReceiptTemplate,
                     EmailSettings, SMSSettings, BackupLog)
from .serializers import (CompanySettingsSerializer, TaxRateSerializer, InvoiceTemplateSerializer,
                          ReceiptTemplateSerializer, EmailSettingsSerializer, SMSSettingsSerializer,
                          BackupLogSerializer)


class CompanySettingsViewSet(viewsets.ModelViewSet):
    queryset = CompanySettings.objects.all()
    serializer_class = CompanySettingsSerializer
    http_method_names = ['get', 'patch', 'put', 'head', 'options']

    def get_object(self):
        return CompanySettings.get_settings()

    @action(detail=False, methods=['get', 'patch', 'put'])
    def current(self, request):
        obj = CompanySettings.get_settings()
        if request.method == 'GET':
            return Response(self.get_serializer(obj).data)
        serializer = self.get_serializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class TaxRateViewSet(viewsets.ModelViewSet):
    queryset = TaxRate.objects.all()
    serializer_class = TaxRateSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'applies_to']
    ordering_fields = ['name', 'rate']
    ordering = ['name']


class InvoiceTemplateViewSet(viewsets.ModelViewSet):
    queryset = InvoiceTemplate.objects.all()
    serializer_class = InvoiceTemplateSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name', 'created_at']


class ReceiptTemplateViewSet(viewsets.ModelViewSet):
    queryset = ReceiptTemplate.objects.all()
    serializer_class = ReceiptTemplateSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['name', 'created_at']


class EmailSettingsViewSet(viewsets.ModelViewSet):
    queryset = EmailSettings.objects.all()
    serializer_class = EmailSettingsSerializer
    http_method_names = ['get', 'patch', 'put', 'head', 'options']

    def get_object(self):
        return EmailSettings.get_settings()


class SMSSettingsViewSet(viewsets.ModelViewSet):
    queryset = SMSSettings.objects.all()
    serializer_class = SMSSettingsSerializer
    http_method_names = ['get', 'patch', 'put', 'head', 'options']

    def get_object(self):
        return SMSSettings.get_settings()


class BackupViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BackupLog.objects.select_related('created_by').all()
    serializer_class = BackupLogSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'status']
    ordering = ['-created_at']

    @action(detail=False, methods=['post'])
    def create_backup(self, request):
        """Trigger a manual database backup."""
        import os
        from django.core.management import call_command
        from django.conf import settings as django_settings

        backup_dir = django_settings.BASE_DIR / 'backups'
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
        file_name = f'db_backup_{timestamp}.sqlite3'
        file_path = backup_dir / file_name

        log = BackupLog.objects.create(
            backup_type='manual',
            file_name=file_name,
            created_by=request.user if request.user.is_authenticated else None,
        )
        try:
            db_path = django_settings.DATABASES['default']['NAME']
            import shutil
            shutil.copy2(db_path, file_path)
            log.status = 'success'
            log.file_size = os.path.getsize(file_path)
        except Exception as e:
            log.status = 'failed'
            log.error_message = str(e)
        log.completed_at = timezone.now()
        log.save()
        return Response(self.get_serializer(log).data)
