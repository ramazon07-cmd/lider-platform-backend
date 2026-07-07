from rest_framework import generics, permissions, viewsets
from django.db.models import Count, Q
from apps.users.models import User
from .models import PointTransaction
from .serializers import LeaderboardUserSerializer, PointTransactionSerializer
from drf_spectacular.utils import extend_schema

@extend_schema(tags=["Points"])
class PointTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PointTransactionSerializer
    permission_classes = (permissions.IsAuthenticated,)
    filterset_fields = ('transaction_type',)

    def get_queryset(self):
        qs = PointTransaction.objects.select_related('created_by', 'user')
        if getattr(self, 'swagger_fake_view', False) or not self.request.user.is_authenticated:
            return qs.none()
        return qs if self.request.user.is_staff else qs.filter(user=self.request.user)

@extend_schema(tags=["Points"])
class LeaderboardView(generics.ListAPIView):
    serializer_class = LeaderboardUserSerializer
    permission_classes = (permissions.AllowAny,)
    pagination_class = None

    def get_queryset(self):
        qs = User.objects.filter(is_active=True, total_points__gt=0).select_related('region').order_by('-total_points', 'date_joined')
        region = self.request.query_params.get('region')
        if region:
            qs = qs.filter(region_id=region)
        return (
            qs.annotate(
                completed_projects=Count(
                    'participations',
                    filter=Q(participations__status='COMPLETED'),
                    distinct=True,
                )
            )[:100]
        )
