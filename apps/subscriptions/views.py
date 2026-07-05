from django.utils import timezone
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from apps.common.permissions import IsAdminOrReadOnly
from .models import SubscriptionPlan, UserSubscription
from .serializers import SubscriptionPlanSerializer, UserSubscriptionSerializer
from .services import get_active_subscription

@extend_schema(tags=['Subscriptions'])
class SubscriptionPlanViewSet(viewsets.ModelViewSet):
    serializer_class = SubscriptionPlanSerializer
    permission_classes = (IsAdminOrReadOnly,)
    queryset = SubscriptionPlan.objects.all()
    filterset_fields = ('is_active',)


@extend_schema(tags=['Subscriptions'])
class UserSubscriptionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserSubscriptionSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        qs = UserSubscription.objects.select_related('plan', 'user')
        if getattr(self, 'swagger_fake_view', False) or not self.request.user.is_authenticated:
            return qs.none()
        return qs if self.request.user.is_staff else qs.filter(user=self.request.user)

    @action(detail=False, methods=('get',))
    def active(self, request):
        subscription = get_active_subscription(request.user)
        if not subscription:
            return Response({'active': False, 'subscription': None})
        return Response({'active': True, 'subscription': self.get_serializer(subscription).data})
