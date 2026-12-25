from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (CustomerViewSet, CustomerAddressViewSet, LoyaltyTransactionViewSet,
                    CreditTransactionViewSet, CustomerNoteViewSet, CustomerPreferenceViewSet,
                    CustomerFeedbackViewSet)

router = DefaultRouter()
router.register(r'customers', CustomerViewSet)
router.register(r'customer-addresses', CustomerAddressViewSet)
router.register(r'loyalty-transactions', LoyaltyTransactionViewSet)
router.register(r'credit-transactions', CreditTransactionViewSet)
router.register(r'customer-notes', CustomerNoteViewSet)
router.register(r'customer-preferences', CustomerPreferenceViewSet)
router.register(r'customer-feedback', CustomerFeedbackViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
