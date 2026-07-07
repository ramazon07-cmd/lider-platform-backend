from django.db.models import Q, Count
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from .models import Project
from .permissions import IsProjectManagerOrReadOnly
from .serializers import ProjectSerializer

@extend_schema(tags=["Projects"])
class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly, IsProjectManagerOrReadOnly)
    filterset_fields = ('organization', 'region', 'district', 'status', 'is_premium_only')
    search_fields = ('title', 'short_description', 'description', 'address')
    ordering_fields = ('created_at', 'application_deadline', 'event_start', 'points')
    lookup_field = 'slug'

    def get_queryset(self):
        qs = (
            Project.objects
            .select_related('organization', 'region', 'district', 'created_by')
            .prefetch_related('questions')
            .annotate(applicants_count=Count('applications', distinct=True))
        )
        user = self.request.user
        if not user.is_authenticated:
            return qs.filter(status=Project.Status.PUBLISHED)
        if user.is_staff:
            return qs
        return qs.filter(
            Q(status=Project.Status.PUBLISHED)
            | Q(created_by=user)
            | Q(organization__owner=user)
            | Q(organization__managers=user)
        ).distinct()

    def perform_create(self, serializer):
        organization = serializer.validated_data['organization']
        user = self.request.user
        if not (user.is_staff or organization.owner_id == user.id or organization.managers.filter(id=user.id).exists()):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Bu tashkilot nomidan loyiha yaratish huquqingiz yo\'q.')
        serializer.save(created_by=user)

    @action(detail=True, methods=('post',), permission_classes=(permissions.IsAuthenticated, IsProjectManagerOrReadOnly))
    def publish(self, request, slug=None):
        project = self.get_object()
        project.status = Project.Status.PUBLISHED
        project.save(update_fields=('status', 'updated_at'))
        return Response(self.get_serializer(project).data)

    @action(detail=True, methods=('post',), permission_classes=(permissions.IsAuthenticated, IsProjectManagerOrReadOnly))
    def cancel(self, request, slug=None):
        project = self.get_object()
        project.status = Project.Status.CANCELLED
        project.save(update_fields=('status', 'updated_at'))
        return Response(self.get_serializer(project).data, status=status.HTTP_200_OK)
