from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BarcodeViewSet, LabelTemplateViewSet

router = DefaultRouter()
router.register(r'barcodes', BarcodeViewSet)
router.register(r'label-templates', LabelTemplateViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
