from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsProjectManagerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return bool(
            user.is_staff
            or obj.organization.owner_id == user.id
            or obj.organization.managers.filter(id=user.id).exists()
        )
