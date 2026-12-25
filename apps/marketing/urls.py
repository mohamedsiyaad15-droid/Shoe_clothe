from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CampaignViewSet, CouponViewSet, LoyaltyRewardViewSet

router = DefaultRouter()
router.register(r'campaigns', CampaignViewSet)
router.register(r'coupons', CouponViewSet)
router.register(r'loyalty-rewards', LoyaltyRewardViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
