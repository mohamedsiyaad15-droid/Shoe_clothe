from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BranchViewSet, BranchTransferViewSet, BranchTransferItemViewSet, BranchExpenseViewSet

router = DefaultRouter()
router.register(r'branches', BranchViewSet)
router.register(r'branch-transfers', BranchTransferViewSet)
router.register(r'branch-transfer-items', BranchTransferItemViewSet)
router.register(r'branch-expenses', BranchExpenseViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
