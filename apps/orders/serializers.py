from rest_framework import serializers
from apps.store.serializers import ProductSerializer
from .models import Cart, CartItem, Order, OrderItem, Transaction


class CartItemSerializer(serializers.ModelSerializer):
    """Cart Item Serializer"""
    product = ProductSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    subtotal = serializers.ReadOnlyField()
    
    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'subtotal', 
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CartSerializer(serializers.ModelSerializer):
    """Cart Serializer"""
    items = CartItemSerializer(many=True, read_only=True)
    total_amount = serializers.ReadOnlyField()
    item_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Cart
        fields = ['id', 'items', 'total_amount', 'item_count', 
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class OrderItemSerializer(serializers.ModelSerializer):
    """Order Item Serializer"""
    product = ProductSerializer(read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'quantity', 'price', 'subtotal', 'created_at']
        read_only_fields = ['id', 'created_at']


class OrderSerializer(serializers.ModelSerializer):
    """Order Serializer"""
    items = OrderItemSerializer(many=True, read_only=True)
    user = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = Order
        fields = ['id', 'order_number', 'user', 'status', 'total_amount',
                  'shipping_address', 'phone', 'notes', 'items', 
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'order_number', 'created_at', 'updated_at']


class OrderCreateSerializer(serializers.ModelSerializer):
    """Order Creation Serializer"""
    class Meta:
        model = Order
        fields = ['shipping_address', 'phone', 'notes']
    
    def create(self, validated_data):
        user = self.context['request'].user
        cart = user.cart
        
        if not cart.items.exists():
            raise serializers.ValidationError("Cart is empty")
        
        # Calculate total
        total_amount = cart.total_amount
        
        # Create order
        order = Order.objects.create(
            user=user,
            total_amount=total_amount,
            **validated_data
        )
        
        # Create order items
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price,
                subtotal=cart_item.subtotal
            )
        
        # Clear cart
        cart.items.all().delete()
        
        return order


class TransactionSerializer(serializers.ModelSerializer):
    """Transaction Serializer"""
    user = serializers.StringRelatedField(read_only=True)
    order = serializers.StringRelatedField(read_only=True)
    order_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = Transaction
        fields = ['id', 'user', 'order', 'order_id', 'transaction_type', 
                  'amount', 'status', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

