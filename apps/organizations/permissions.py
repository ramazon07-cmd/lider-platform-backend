from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsOrganizationManagerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return bool(user.is_staff or obj.owner_id == user.id or obj.managers.filter(id=user.id).exists())
