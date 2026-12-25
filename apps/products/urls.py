from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (CategoryViewSet, BrandViewSet, SupplierViewSet, ProductViewSet,
                    ProductImageViewSet, PriceHistoryViewSet, ProductReviewViewSet, ProductTagViewSet)

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'brands', BrandViewSet)
router.register(r'suppliers', SupplierViewSet)
router.register(r'products', ProductViewSet)
router.register(r'product-images', ProductImageViewSet)
router.register(r'price-history', PriceHistoryViewSet)
router.register(r'reviews', ProductReviewViewSet)
router.register(r'tags', ProductTagViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
