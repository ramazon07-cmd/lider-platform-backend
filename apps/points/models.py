from django.conf import settings
from django.db import models


class PointTransaction(models.Model):
    class Type(models.TextChoices):
        PROJECT_COMPLETION = 'PROJECT_COMPLETION', 'Loyiha bajarildi'
        SOCIAL_TASK = 'SOCIAL_TASK', 'Ijtimoiy vazifa'
        REFERRAL = 'REFERRAL', 'Taklif'
        BONUS = 'BONUS', 'Bonus'
        REWARD_PURCHASE = 'REWARD_PURCHASE', 'Sovg\'a xaridi'
        REFUND = 'REFUND', 'Qaytarish'
        ADMIN_ADJUSTMENT = 'ADMIN_ADJUSTMENT', 'Admin tuzatishi'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='point_transactions')
    amount = models.IntegerField()
    balance_after = models.PositiveIntegerField()
    transaction_type = models.CharField(max_length=40, choices=Type.choices)
    description = models.CharField(max_length=300)
    idempotency_key = models.CharField(max_length=160, unique=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_point_transactions',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)
        indexes = [models.Index(fields=('user', '-created_at'))]

    def __str__(self):
        return f'{self.user}: {self.amount:+d}'
