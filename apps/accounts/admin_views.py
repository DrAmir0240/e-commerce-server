from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser as DRFIsAdminUser
from .permissions import IsAdminUser
from django.contrib.auth.hashers import make_password
from .models import User
from .serializers import UserSerializer


class AdminUserViewSet(viewsets.ModelViewSet):
    """Admin User Management ViewSet"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]
    
    def get_queryset(self):
        role = self.request.query_params.get('role', None)
        queryset = User.objects.all()
        if role:
            queryset = queryset.filter(role=role)
        return queryset.order_by('-created_at')
    
    @action(detail=False, methods=['get'])
    def customers(self, request):
        """Get all customers"""
        customers = User.objects.filter(role='customer')
        serializer = self.get_serializer(customers, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def admins(self, request):
        """Get all admins"""
        admins = User.objects.filter(role='admin')
        serializer = self.get_serializer(admins, many=True)
        return Response(serializer.data)
    
    def create(self, request, *args, **kwargs):
        """Create user (Admin only)"""
        data = request.data.copy()
        if 'password' in data:
            data['password'] = make_password(data['password'])
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['patch'])
    def update_balance(self, request, pk=None):
        """Update user balance"""
        user = self.get_object()
        amount = request.data.get('amount')
        
        if amount is None:
            return Response(
                {'error': 'amount is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            amount = float(amount)
            user.balance = amount
            user.save()
            serializer = self.get_serializer(user)
            return Response(serializer.data)
        except ValueError:
            return Response(
                {'error': 'Invalid amount'},
                status=status.HTTP_400_BAD_REQUEST
            )

