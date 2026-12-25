from rest_framework import viewsets, filters, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth import authenticate, login
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from .models import User, Role, Branch, Department, LoginHistory, ActivityLog, Permission
from .serializers import (UserSerializer, UserListSerializer, RoleSerializer, BranchSerializer,
                         DepartmentSerializer, PermissionSerializer, LoginHistorySerializer,
                         ActivityLogSerializer, ChangePasswordSerializer, LoginSerializer,
                         TwoFactorVerifySerializer)


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name']
    ordering = ['name']


class BranchViewSet(viewsets.ModelViewSet):
    queryset = Branch.objects.all()
    serializer_class = BranchSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'country']
    search_fields = ['name', 'code', 'city']
    ordering_fields = ['name']
    ordering = ['name']


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.select_related('branch').all()
    serializer_class = DepartmentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['branch']
    search_fields = ['name', 'branch__name']
    ordering_fields = ['name']


class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.select_related('role').all()
    serializer_class = PermissionSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['role', 'resource', 'action', 'granted']
    ordering_fields = ['role', 'resource']


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related('branch', 'department', 'custom_role').all()
    serializer_class = UserSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['role', 'is_active', 'is_staff', 'branch', 'department']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'employee_id']
    ordering_fields = ['username', 'created_at']
    ordering = ['username']

    def get_serializer_class(self):
        if self.action == 'list':
            return UserListSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ['create', 'login']:
            return [AllowAny()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        
        user = authenticate(username=username, password=password)
        
        if not user:
            # Log failed login attempt
            LoginHistory.objects.create(
                user=None,
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                status='failed'
            )
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        
        if not user.is_active:
            return Response({'error': 'Account is disabled'}, status=status.HTTP_403_FORBIDDEN)
        
        # Log successful login
        LoginHistory.objects.create(
            user=user,
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            status='success'
        )
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        })

    @action(detail=False, methods=['post'])
    def logout(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            # Update login history
            last_login = LoginHistory.objects.filter(user=request.user, status='success').last()
            if last_login:
                last_login.logout_time = timezone.now()
                last_login.save()
            
            return Response({'message': 'Successfully logged out'})
        except Exception:
            return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response({'error': 'Old password is incorrect'}, status=status.HTTP_400_BAD_REQUEST)
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        ActivityLog.objects.create(
            user=user,
            action='update',
            model_name='User',
            object_id=str(user.id),
            description='Password changed',
            ip_address=self.get_client_ip(request)
        )
        
        return Response({'message': 'Password changed successfully'})

    @action(detail=True, methods=['post'])
    def activate_2fa(self, request, pk=None):
        user = self.get_object()
        user.is_two_factor_enabled = True
        user.generate_qr_code()
        user.save()
        return Response({'message': '2FA activated', 'qr_code': user.qr_code.url if user.qr_code else None})

    @action(detail=True, methods=['post'])
    def deactivate_2fa(self, request, pk=None):
        user = self.get_object()
        user.is_two_factor_enabled = False
        user.qr_code.delete()
        user.save()
        return Response({'message': '2FA deactivated'})

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class LoginHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LoginHistory.objects.select_related('user').all()
    serializer_class = LoginHistorySerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'status']
    ordering_fields = ['login_time']
    ordering = ['-login_time']


class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ActivityLog.objects.select_related('user').all()
    serializer_class = ActivityLogSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['user', 'action', 'model_name']
    search_fields = ['user__username', 'model_name', 'description']
    ordering_fields = ['timestamp']
    ordering = ['-timestamp']


class CurrentUserView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
