from rest_framework import permissions


class IsTenantObject(permissions.BasePermission):
    """Ensure the object's tenant matches the user's tenant."""

    def has_object_permission(self, request, view, obj):
        obj_tenant = getattr(obj, 'tenant', None)
        user_tenant = getattr(request.user, 'tenant', None)
        return obj_tenant is None or obj_tenant == user_tenant


class IsOwner(permissions.BasePermission):
    def has_permission(self, request, view):
        return getattr(request.user, 'role', None) == 'owner'


class IsStaff(permissions.BasePermission):
    def has_permission(self, request, view):
        return getattr(request.user, 'role', None) == 'staff'


class OwnerOrStaffForWrite(permissions.BasePermission):
    """Allow owners full access; staff can write if staff role; read allowed for authenticated tenant members."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        role = getattr(request.user, 'role', None)
        return role in ('owner', 'staff')
