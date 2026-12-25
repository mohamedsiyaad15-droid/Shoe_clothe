from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (RoleViewSet, BranchViewSet, DepartmentViewSet, PermissionViewSet,
                    UserViewSet, LoginHistoryViewSet, ActivityLogViewSet, CurrentUserView)

router = DefaultRouter()
router.register(r'roles', RoleViewSet)
router.register(r'branches', BranchViewSet)
router.register(r'departments', DepartmentViewSet)
router.register(r'permissions', PermissionViewSet)
router.register(r'users', UserViewSet)
router.register(r'login-history', LoginHistoryViewSet)
router.register(r'activity-logs', ActivityLogViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('me/', CurrentUserView.as_view(), name='current-user'),
]
