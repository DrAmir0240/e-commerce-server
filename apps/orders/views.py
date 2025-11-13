from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem, Order, Transaction
from .serializers import (
    CartSerializer, CartItemSerializer, OrderSerializer,
    OrderCreateSerializer, TransactionSerializer
)


class CartViewSet(viewsets.ModelViewSet):
    """Cart ViewSet"""
    serializer_class = CartSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return Cart.objects.filter(user=self.request.user)
    
    def get_object(self):
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return cart
    
    def get_serializer_context(self):
        return {'request': self.request}
    
    @action(detail=False, methods=['get', 'post', 'put', 'delete'])
    def items(self, request):
        """Manage cart items"""
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        if request.method == 'GET':
            items = cart.items.all()
            serializer = CartItemSerializer(items, many=True, context={'request': request})
            return Response(serializer.data)
        
        elif request.method == 'POST':
            serializer = CartItemSerializer(data=request.data)
            if serializer.is_valid():
                product_id = serializer.validated_data['product_id']
                quantity = serializer.validated_data.get('quantity', 1)
                
                cart_item, created = CartItem.objects.get_or_create(
                    cart=cart,
                    product_id=product_id,
                    defaults={'quantity': quantity}
                )
                
                if not created:
                    cart_item.quantity += quantity
                    cart_item.save()
                
                serializer = CartItemSerializer(cart_item, context={'request': request})
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        elif request.method == 'PUT':
            item_id = request.data.get('item_id')
            quantity = request.data.get('quantity')
            
            if not item_id or not quantity:
                return Response(
                    {'error': 'item_id and quantity are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
            cart_item.quantity = quantity
            cart_item.save()
            
            serializer = CartItemSerializer(cart_item, context={'request': request})
            return Response(serializer.data)
        
        elif request.method == 'DELETE':
            item_id = request.data.get('item_id')
            if item_id:
                cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
                cart_item.delete()
                return Response({'message': 'Item removed from cart'}, status=status.HTTP_204_NO_CONTENT)
            else:
                cart.items.all().delete()
                return Response({'message': 'Cart cleared'}, status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['delete'])
    def clear(self, request):
        """Clear all cart items"""
        cart, created = Cart.objects.get_or_create(user=request.user)
        cart.items.all().delete()
        return Response({'message': 'Cart cleared'}, status=status.HTTP_204_NO_CONTENT)


class OrderViewSet(viewsets.ModelViewSet):
    """Order ViewSet"""
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_admin_user:
            return Order.objects.all()
        return Order.objects.filter(user=self.request.user)
    
    def get_serializer_context(self):
        return {'request': self.request}
    
    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer
    
    def create(self, request, *args, **kwargs):
        """Create order from cart"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        
        # Create transaction for payment
        Transaction.objects.create(
            user=request.user,
            order=order,
            transaction_type='payment',
            amount=order.total_amount,
            status='completed',
            description=f'Payment for order {order.order_number}'
        )
        
        response_serializer = OrderSerializer(order, context={'request': request})
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        """Update order status (Admin only)"""
        if not request.user.is_admin_user:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        order = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Order.STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order.status = new_status
        order.save()
        
        serializer = self.get_serializer(order)
        return Response(serializer.data)


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    """Transaction ViewSet"""
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_admin_user:
            return Transaction.objects.all()
        return Transaction.objects.filter(user=self.request.user)

