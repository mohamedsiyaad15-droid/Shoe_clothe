from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OnlineStoreViewSet, OnlineOrderViewSet, ProductSyncLogViewSet

router = DefaultRouter()
router.register(r'stores', OnlineStoreViewSet)
router.register(r'orders', OnlineOrderViewSet)
router.register(r'sync-logs', ProductSyncLogViewSet, basename='sync-logs')

urlpatterns = [
    path('', include(router.urls)),
]
