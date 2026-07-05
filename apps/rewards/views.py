from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from apps.common.permissions import IsAdminOrReadOnly
from .models import Reward, RewardRedemption
from .serializers import RewardRedemptionSerializer, RewardSerializer
from .services import redeem_reward, reject_redemption

@extend_schema(tags=["Rewards"])
class RewardViewSet(viewsets.ModelViewSet):
    serializer_class = RewardSerializer
    permission_classes = (IsAdminOrReadOnly,)
    filterset_fields = ('is_active',)
    search_fields = ('name', 'description')
    ordering_fields = ('required_points', 'stock', 'created_at')

    def get_queryset(self):
        qs = Reward.objects.all()
        return qs if self.request.user.is_staff else qs.filter(is_active=True)

    @action(detail=True, methods=('post',), permission_classes=(permissions.IsAuthenticated,))
    def redeem(self, request, pk=None):
        address = request.data.get('delivery_address', '').strip()
        if not address:
            return Response({'delivery_address': 'Manzil kerak.'}, status=status.HTTP_400_BAD_REQUEST)
        redemption = redeem_reward(user=request.user, reward=self.get_object(), delivery_address=address)
        return Response(RewardRedemptionSerializer(redemption).data, status=status.HTTP_201_CREATED)

@extend_schema(tags=["Rewards"])
class RewardRedemptionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RewardRedemptionSerializer
    permission_classes = (permissions.IsAuthenticated,)
    filterset_fields = ('status', 'reward')

    def get_queryset(self):
        qs = RewardRedemption.objects.select_related('user', 'reward')
        if getattr(self, 'swagger_fake_view', False) or not self.request.user.is_authenticated:
            return qs.none()
        return qs if self.request.user.is_staff else qs.filter(user=self.request.user)

    @action(detail=True, methods=('post',), permission_classes=(permissions.IsAdminUser,))
    def reject(self, request, pk=None):
        reason = request.data.get('reason', '').strip()
        if not reason:
            return Response({'reason': 'Sabab kerak.'}, status=status.HTTP_400_BAD_REQUEST)
        item = reject_redemption(redemption=self.get_object(), admin_user=request.user, reason=reason)
        return Response(self.get_serializer(item).data)
