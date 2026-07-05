from rest_framework import permissions, viewsets
from .models import Organization
from .permissions import IsOrganizationManagerOrReadOnly
from .serializers import OrganizationSerializer
from drf_spectacular.utils import extend_schema


@extend_schema(tags=["Organizations"])
class OrganizationViewSet(viewsets.ModelViewSet):
    serializer_class = OrganizationSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly, IsOrganizationManagerOrReadOnly)
    filterset_fields = ('is_partner', 'is_verified', 'is_active')
    search_fields = ('name', 'description')
    ordering_fields = ('name', 'created_at')

    def get_queryset(self):
        qs = Organization.objects.select_related('owner').prefetch_related('managers')
        if self.request.user.is_staff:
            return qs
        return qs.filter(is_active=True)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
