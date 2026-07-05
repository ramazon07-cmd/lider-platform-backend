from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.common.models import TimeStampedModel
from .managers import UserManager


class User(AbstractUser, TimeStampedModel):
    class Role(models.TextChoices):
        USER = 'USER', 'Foydalanuvchi'
        REVIEWER = 'REVIEWER', 'Ariza tekshiruvchi'
        MODERATOR = 'MODERATOR', 'Moderator'
        ORGANIZATION_MANAGER = 'ORGANIZATION_MANAGER', 'Tashkilot menejeri'
        ADMIN = 'ADMIN', 'Admin'

    username = None
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    region = models.ForeignKey('geography.Region', on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    district = models.ForeignKey('geography.District', on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    role = models.CharField(max_length=30, choices=Role.choices, default=Role.USER)
    total_points = models.PositiveIntegerField(default=0)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    objects = UserManager()

    class Meta:
        ordering = ('-date_joined',)

    def __str__(self):
        return self.email
