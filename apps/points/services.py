from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework.exceptions import ValidationError

from .models import PointTransaction

User = get_user_model()


@transaction.atomic
def change_points(*, user, amount, transaction_type, description, idempotency_key, created_by=None):
    existing = PointTransaction.objects.filter(idempotency_key=idempotency_key).first()
    if existing:
        return existing, False
    locked_user = User.objects.select_for_update().get(pk=user.pk)
    new_balance = locked_user.total_points + amount
    if new_balance < 0:
        raise ValidationError('Ball yetarli emas.')
    locked_user.total_points = new_balance
    locked_user.save(update_fields=('total_points', 'updated_at'))
    item = PointTransaction.objects.create(
        user=locked_user,
        amount=amount,
        balance_after=new_balance,
        transaction_type=transaction_type,
        description=description,
        idempotency_key=idempotency_key,
        created_by=created_by,
    )
    return item, True
