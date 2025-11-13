from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet, ProductViewSet, BannerViewSet,
    NavigationItemViewSet, FooterViewSet, AboutUsViewSet
)
from .admin_views import AdminProductViewSet, AdminCategoryViewSet

router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'banners', BannerViewSet, basename='banner')
router.register(r'navigation', NavigationItemViewSet, basename='navigation')
router.register(r'footer', FooterViewSet, basename='footer')
router.register(r'about', AboutUsViewSet, basename='about')

# Admin routes
admin_router = DefaultRouter()
admin_router.register(r'admin/products', AdminProductViewSet, basename='admin-product')
admin_router.register(r'admin/categories', AdminCategoryViewSet, basename='admin-category')

urlpatterns = [
    path('', include(router.urls)),
    path('', include(admin_router.urls)),
]

