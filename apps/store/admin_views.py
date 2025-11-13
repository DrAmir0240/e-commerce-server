from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsAdminUser
from .models import Product, Category
from .serializers import ProductSerializer, ProductDetailSerializer, CategorySerializer


class AdminProductViewSet(viewsets.ModelViewSet):
    """Admin Product Management ViewSet"""
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminUser]
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductSerializer
    
    def get_queryset(self):
        queryset = Product.objects.all()
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category_id=category)
        return queryset.select_related('category').prefetch_related('images')
    
    def get_serializer_context(self):
        return {'request': self.request}
    
    @action(detail=True, methods=['patch'])
    def update_stock(self, request, pk=None):
        """Update product stock"""
        product = self.get_object()
        stock = request.data.get('stock')
        
        if stock is None:
            return Response(
                {'error': 'stock is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            product.stock = int(stock)
            product.save()
            serializer = self.get_serializer(product, context={'request': request})
            return Response(serializer.data)
        except ValueError:
            return Response(
                {'error': 'Invalid stock value'},
                status=status.HTTP_400_BAD_REQUEST
            )


class AdminCategoryViewSet(viewsets.ModelViewSet):
    """Admin Category Management ViewSet"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminUser]
    
    def get_serializer_context(self):
        return {'request': self.request}

