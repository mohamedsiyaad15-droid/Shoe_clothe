from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (SupplierViewSet, SupplierContactViewSet, SupplierPerformanceViewSet,
                    SupplierDocumentViewSet, SupplierPaymentViewSet, SupplierNoteViewSet,
                    SupplierAgreementViewSet)

router = DefaultRouter()
router.register(r'suppliers', SupplierViewSet)
router.register(r'supplier-contacts', SupplierContactViewSet)
router.register(r'supplier-performance', SupplierPerformanceViewSet)
router.register(r'supplier-documents', SupplierDocumentViewSet)
router.register(r'supplier-payments', SupplierPaymentViewSet)
router.register(r'supplier-notes', SupplierNoteViewSet)
router.register(r'supplier-agreements', SupplierAgreementViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
