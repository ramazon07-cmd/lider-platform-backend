from django.db import transaction
from rest_framework.exceptions import ValidationError

from apps.notifications.services import create_notification
from apps.points.models import PointTransaction
from apps.points.services import change_points
from .models import Reward, RewardRedemption


@transaction.atomic
def redeem_reward(*, user, reward, delivery_address):
    reward = Reward.objects.select_for_update().get(pk=reward.pk)
    if not reward.is_active:
        raise ValidationError('Bu sovg\'a faol emas.')
    if reward.stock < 1:
        raise ValidationError('Sovg\'a omborda qolmagan.')
    redemption = RewardRedemption.objects.create(
        user=user,
        reward=reward,
        points_spent=reward.required_points,
        delivery_address=delivery_address,
    )
    change_points(
        user=user,
        amount=-reward.required_points,
        transaction_type=PointTransaction.Type.REWARD_PURCHASE,
        description=f'“{reward.name}” sovg\'asi olindi',
        idempotency_key=f'reward-redemption:{redemption.id}',
        created_by=user,
    )
    reward.stock -= 1
    reward.save(update_fields=('stock', 'updated_at'))
    create_notification(
        user=user,
        title='Sovg\'a buyurtmasi qabul qilindi',
        message=f'“{reward.name}” uchun buyurtmangiz qabul qilindi.',
        notification_type='REWARD_REQUESTED',
    )
    return redemption


@transaction.atomic
def reject_redemption(*, redemption, admin_user, reason):
    redemption = RewardRedemption.objects.select_for_update().select_related('reward', 'user').get(pk=redemption.pk)
    if redemption.status != RewardRedemption.Status.REQUESTED:
        raise ValidationError('Faqat kutilayotgan buyurtmani rad etish mumkin.')
    change_points(
        user=redemption.user,
        amount=redemption.points_spent,
        transaction_type=PointTransaction.Type.REFUND,
        description=f'“{redemption.reward.name}” uchun ball qaytarildi',
        idempotency_key=f'reward-refund:{redemption.id}',
        created_by=admin_user,
    )
    reward = Reward.objects.select_for_update().get(pk=redemption.reward_id)
    reward.stock += 1
    reward.save(update_fields=('stock', 'updated_at'))
    redemption.status = RewardRedemption.Status.REJECTED
    redemption.rejection_reason = reason
    redemption.save(update_fields=('status', 'rejection_reason', 'updated_at'))
    return redemption
