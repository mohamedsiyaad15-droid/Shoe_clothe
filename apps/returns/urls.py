from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductReturnViewSet, WarrantyClaimViewSet

router = DefaultRouter()
router.register(r'product-returns', ProductReturnViewSet)
router.register(r'warranty-claims', WarrantyClaimViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
