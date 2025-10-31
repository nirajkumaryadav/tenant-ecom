from rest_framework import viewsets, status, generics
from rest_framework.response import Response
from rest_framework.decorators import action
from django.contrib.auth import get_user_model
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Tenant, Product, Order
from .serializers import (
    TenantSerializer, ProductSerializer, OrderSerializer,
    UserRegisterSerializer, MyTokenObtainPairSerializer
)
from .permissions import IsTenantObject, OwnerOrStaffForWrite

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegisterSerializer


class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated, OwnerOrStaffForWrite, IsTenantObject]

    def get_queryset(self):
        tenant = getattr(self.request.user, 'tenant', None)
        return Product.objects.filter(tenant=tenant)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, tenant=self.request.user.tenant)


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, OwnerOrStaffForWrite, IsTenantObject]

    def get_queryset(self):
        tenant = getattr(self.request.user, 'tenant', None)
        return Order.objects.filter(tenant=tenant)

    def perform_create(self, serializer):
        # ensure tenant and customer assigned correctly
        serializer.save(tenant=self.request.user.tenant, customer=self.request.user)

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def place(self, request):
        """Endpoint to place an order (customer-facing). Expects items list and total."""
        data = request.data.copy()
        data['tenant'] = request.user.tenant.id if request.user.tenant else None
        data['customer'] = request.user.id
        serializer = OrderSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
