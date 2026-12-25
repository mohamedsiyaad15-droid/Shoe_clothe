"""
URL configuration for ERP System.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from django.contrib.auth import views as auth_views
from . import views
from . import crud

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/login/', auth_views.LoginView.as_view(
        template_name='registration/login.html',
        redirect_authenticated_user=True,
    ), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(
        next_page='login',
    ), name='logout'),
    path('', views.dashboard, name='dashboard'),
    path('products/', views.products, name='products'),
    path('inventory/', views.inventory, name='inventory'),
    path('pos/', views.pos, name='pos'),
    path('customers/', views.customers, name='customers'),
    path('suppliers/', views.suppliers, name='suppliers'),
    path('purchasing/', views.purchasing, name='purchasing'),
    path('accounting/', views.accounting, name='accounting'),
    path('employees/', views.employees, name='employees'),
    path('users/', views.users_page, name='users_page'),
    path('reports/', views.reports, name='reports'),
    path('returns/', views.returns, name='returns'),
    path('branches/', views.branches, name='branches'),
    path('notifications/', views.notifications_page, name='notifications'),
    path('marketing/', views.marketing, name='marketing'),
    path('barcode/', views.barcode_page, name='barcode'),
    path('ecommerce/', views.ecommerce, name='ecommerce'),
    path('settings/', views.settings, name='settings'),
    path('crud/<slug:slug>/new/', crud.crud_form, name='crud_new'),
    path('crud/<slug:slug>/<str:pk>/edit/', crud.crud_form, name='crud_edit'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    path('api/', include([
        path('auth/', include('apps.users.urls')),
        path('products/', include('apps.products.urls')),
        path('inventory/', include('apps.inventory.urls')),
        path('sales/', include('apps.sales.urls')),
        path('customers/', include('apps.customers.urls')),
        path('suppliers/', include('apps.suppliers.urls')),
        path('purchasing/', include('apps.purchasing.urls')),
        path('accounting/', include('apps.accounting.urls')),
        path('employees/', include('apps.employees.urls')),
        path('reports/', include('apps.reports.urls')),
        path('marketing/', include('apps.marketing.urls')),
        path('returns/', include('apps.returns.urls')),
        path('branches/', include('apps.branches.urls')),
        path('notifications/', include('apps.notifications.urls')),
        path('barcode/', include('apps.barcode.urls')),
        path('settings/', include('apps.settings.urls')),
        path('ecommerce/', include('apps.ecommerce.urls')),
    ])),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
