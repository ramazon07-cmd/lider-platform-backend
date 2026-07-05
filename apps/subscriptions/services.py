from django.utils import timezone
from .models import UserSubscription


def get_active_subscription(user):
    if not getattr(user, 'is_authenticated', False):
        return None
    now = timezone.now()
    return (
        UserSubscription.objects.select_related('plan')
        .filter(
            user=user,
            status=UserSubscription.Status.ACTIVE,
            starts_at__lte=now,
            expires_at__gt=now,
            plan__is_active=True,
        )
        .order_by('-expires_at')
        .first()
    )
