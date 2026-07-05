from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.notifications.services import create_notification
from apps.points.models import PointTransaction
from apps.points.services import change_points
from apps.subscriptions.services import get_active_subscription
from .models import Participation


@transaction.atomic
def complete_participation(*, participation, moderator):
    participation = Participation.objects.select_for_update().select_related('project', 'user').get(pk=participation.pk)
    if participation.status == Participation.Status.COMPLETED:
        return participation
    if participation.status not in {Participation.Status.SELECTED, Participation.Status.ACTIVE}:
        raise ValidationError('Bu ishtirokni yakunlab bo\'lmaydi.')
    subscription = get_active_subscription(participation.user)
    multiplier = subscription.plan.points_multiplier if subscription else Decimal('1.00')
    awarded = int((Decimal(participation.project.points) * multiplier).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
    change_points(
        user=participation.user,
        amount=awarded,
        transaction_type=PointTransaction.Type.PROJECT_COMPLETION,
        description=f'“{participation.project.title}” loyihasi bajarildi',
        idempotency_key=f'participation-complete:{participation.id}',
        created_by=moderator,
    )
    participation.status = Participation.Status.COMPLETED
    participation.attendance_confirmed = True
    participation.task_completed = True
    participation.completed_at = timezone.now()
    participation.awarded_points = awarded
    participation.confirmed_by = moderator
    participation.save(update_fields=(
        'status', 'attendance_confirmed', 'task_completed', 'completed_at',
        'awarded_points', 'confirmed_by', 'updated_at'
    ))
    create_notification(
        user=participation.user,
        title='Ball berildi',
        message=f'“{participation.project.title}” uchun {awarded} ball oldingiz.',
        notification_type='POINTS_AWARDED',
    )
    return participation
