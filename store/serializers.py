from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Tenant, Product, Order
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = ['id', 'name', 'domain', 'contact_email']


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    tenant = serializers.PrimaryKeyRelatedField(queryset=Tenant.objects.all())

    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'email', 'role', 'tenant')

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'tenant', 'name', 'description', 'price', 'created_by']
        read_only_fields = ['created_by']


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['id', 'tenant', 'customer', 'created_at', 'total', 'items']


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # add custom claims
        token['role'] = user.role
        token['tenant_id'] = user.tenant.id if user.tenant else None
        return token
