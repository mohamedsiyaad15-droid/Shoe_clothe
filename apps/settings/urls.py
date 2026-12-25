from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (CompanySettingsViewSet, TaxRateViewSet, InvoiceTemplateViewSet,
                    ReceiptTemplateViewSet, EmailSettingsViewSet, SMSSettingsViewSet,
                    BackupViewSet)

router = DefaultRouter()
router.register(r'company-settings', CompanySettingsViewSet, basename='company-settings')
router.register(r'tax-rates', TaxRateViewSet)
router.register(r'invoice-templates', InvoiceTemplateViewSet)
router.register(r'receipt-templates', ReceiptTemplateViewSet)
router.register(r'email-settings', EmailSettingsViewSet, basename='email-settings')
router.register(r'sms-settings', SMSSettingsViewSet, basename='sms-settings')
router.register(r'backups', BackupViewSet, basename='backups')

urlpatterns = [
    path('', include(router.urls)),
]
