from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import Tenant, Product, Order

User = get_user_model()

@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'domain', 'contact_email')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant', 'price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'tenant', 'customer', 'created_at', 'total')
    # hide tenant in the admin form and infer it from the selected customer
    exclude = ('tenant',)

    def save_model(self, request, obj, form, change):
        # If tenant wasn't provided (we excluded it from the form), try to set it
        if not getattr(obj, 'tenant', None) and getattr(obj, 'customer', None):
            obj.tenant = obj.customer.tenant
        super().save_model(request, obj, form, change)

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'role', 'tenant')
