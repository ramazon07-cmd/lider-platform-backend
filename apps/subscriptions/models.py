from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models import TimeStampedModel


class SubscriptionPlan(TimeStampedModel):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    duration_days = models.PositiveIntegerField(default=30)
    points_multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.50)
    unlimited_applications = models.BooleanField(default=True)
    application_priority = models.PositiveSmallIntegerField(default=100)
    benefits = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ('price',)

    def __str__(self):
        return self.name


class UserSubscription(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Kutilmoqda'
        ACTIVE = 'ACTIVE', 'Faol'
        EXPIRED = 'EXPIRED', 'Tugagan'
        CANCELLED = 'CANCELLED', 'Bekor qilingan'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, related_name='subscriptions')
    starts_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    payment_reference = models.CharField(max_length=150, blank=True)

    class Meta:
        ordering = ('-expires_at',)
        indexes = [models.Index(fields=('user', 'status', 'expires_at'))]

    @property
    def is_current(self):
        now = timezone.now()
        return self.status == self.Status.ACTIVE and self.starts_at <= now < self.expires_at

    def __str__(self):
        return f'{self.user} — {self.plan}'
