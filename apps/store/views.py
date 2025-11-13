from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import Category, Product, Banner, NavigationItem, Footer, AboutUs
from .serializers import (
    CategorySerializer, ProductSerializer, ProductDetailSerializer,
    BannerSerializer, NavigationItemSerializer, FooterSerializer, AboutUsSerializer
)


class CategoryViewSet(viewsets.ModelViewSet):
    """Category ViewSet"""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']
    
    def get_queryset(self):
        if self.request.user.is_authenticated and self.request.user.is_admin_user:
            return Category.objects.all()
        return Category.objects.filter(is_active=True)
    
    def get_serializer_context(self):
        return {'request': self.request}


class ProductViewSet(viewsets.ModelViewSet):
    """Product ViewSet"""
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'is_featured', 'is_bestseller']
    search_fields = ['name', 'description']
    ordering_fields = ['price', 'created_at', 'name']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = Product.objects.all()
        if not (self.request.user.is_authenticated and self.request.user.is_admin_user):
            queryset = queryset.filter(is_active=True)
        
        # Category filter
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category__slug=category)
        
        # Search
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )
        
        return queryset.select_related('category').prefetch_related('images')
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductSerializer
    
    @action(detail=False, methods=['get'])
    def bestsellers(self, request):
        """Get top 4 best-selling products"""
        products = self.get_queryset().filter(is_bestseller=True)[:4]
        serializer = self.get_serializer(products, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def newest(self, request):
        """Get top 4 newest products"""
        products = self.get_queryset().order_by('-created_at')[:4]
        serializer = self.get_serializer(products, many=True, context={'request': request})
        return Response(serializer.data)
    
    def get_serializer_context(self):
        return {'request': self.request}


class BannerViewSet(viewsets.ModelViewSet):
    """Banner ViewSet"""
    queryset = Banner.objects.filter(is_active=True).order_by('order')
    serializer_class = BannerSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        if self.request.user.is_authenticated and self.request.user.is_admin_user:
            return Banner.objects.all().order_by('order')
        return Banner.objects.filter(is_active=True).order_by('order')
    
    def get_serializer_context(self):
        return {'request': self.request}


class NavigationItemViewSet(viewsets.ModelViewSet):
    """Navigation Item ViewSet"""
    queryset = NavigationItem.objects.filter(is_active=True).order_by('order')
    serializer_class = NavigationItemSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        if self.request.user.is_authenticated and self.request.user.is_admin_user:
            return NavigationItem.objects.all().order_by('order')
        return NavigationItem.objects.filter(is_active=True).order_by('order')


class FooterViewSet(viewsets.ReadOnlyModelViewSet):
    """Footer ViewSet (Read Only)"""
    queryset = Footer.objects.all()
    serializer_class = FooterSerializer
    
    @action(detail=False, methods=['get'])
    def info(self, request):
        """Get footer information"""
        footer = Footer.objects.first()
        if footer:
            serializer = self.get_serializer(footer)
            return Response(serializer.data)
        return Response({'message': 'Footer information not found'}, status=status.HTTP_404_NOT_FOUND)


class AboutUsViewSet(viewsets.ReadOnlyModelViewSet):
    """About Us ViewSet"""
    queryset = AboutUs.objects.filter(is_active=True)
    serializer_class = AboutUsSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        if self.request.user.is_authenticated and self.request.user.is_admin_user:
            return AboutUs.objects.all()
        return AboutUs.objects.filter(is_active=True)
    
    def get_serializer_context(self):
        return {'request': self.request}
    
    @action(detail=False, methods=['get'])
    def content(self, request):
        """Get About Us content"""
        about = AboutUs.objects.filter(is_active=True).first()
        if about:
            serializer = self.get_serializer(about, context={'request': request})
            return Response(serializer.data)
        return Response({'message': 'About Us content not found'}, status=status.HTTP_404_NOT_FOUND)

