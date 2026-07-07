from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Reward(TimeStampedModel):
    name = models.CharField(max_length=180)
    image = models.ImageField(upload_to='rewards/', blank=True)
    category = models.CharField(max_length=80, blank=True, default='Merch')
    description = models.TextField(blank=True)
    required_points = models.PositiveIntegerField()
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ('required_points',)

    def __str__(self):
        return self.name


class RewardRedemption(TimeStampedModel):
    class Status(models.TextChoices):
        REQUESTED = 'REQUESTED', 'So\'raldi'
        APPROVED = 'APPROVED', 'Tasdiqlandi'
        DELIVERED = 'DELIVERED', 'Yetkazildi'
        REJECTED = 'REJECTED', 'Rad etildi'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reward_redemptions')
    reward = models.ForeignKey(Reward, on_delete=models.PROTECT, related_name='redemptions')
    points_spent = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)
    delivery_address = models.CharField(max_length=350)
    rejection_reason = models.TextField(blank=True)

    class Meta:
        ordering = ('-created_at',)
