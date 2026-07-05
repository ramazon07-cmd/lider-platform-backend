from rest_framework.permissions import BasePermission


def can_manage_project(user, project):
    return bool(
        user.is_staff
        or project.organization.owner_id == user.id
        or project.organization.managers.filter(id=user.id).exists()
        or user.role in {'REVIEWER', 'MODERATOR', 'ADMIN'}
    )


class IsApplicationOwnerOrProjectManager(BasePermission):
    def has_object_permission(self, request, view, obj):
        return bool(obj.user_id == request.user.id or can_manage_project(request.user, obj.project))
