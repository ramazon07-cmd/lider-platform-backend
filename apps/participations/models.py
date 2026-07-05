from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class Participation(TimeStampedModel):
    class Status(models.TextChoices):
        SELECTED = 'SELECTED', 'Tanlangan'
        ACTIVE = 'ACTIVE', 'Faol'
        COMPLETED = 'COMPLETED', 'Bajarilgan'
        FAILED = 'FAILED', 'Bajarilmagan'
        REMOVED = 'REMOVED', 'Chetlatilgan'

    application = models.OneToOneField('applications.ProjectApplication', on_delete=models.CASCADE, related_name='participation')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='participations')
    project = models.ForeignKey('projects.Project', on_delete=models.CASCADE, related_name='participations')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SELECTED)
    attendance_confirmed = models.BooleanField(default=False)
    task_completed = models.BooleanField(default=False)
    completion_proof = models.FileField(upload_to='completion_proofs/', blank=True)
    certificate = models.FileField(upload_to='certificates/', blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    awarded_points = models.PositiveIntegerField(default=0)
    confirmed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='confirmed_participations',
    )

    class Meta:
        ordering = ('-created_at',)
        constraints = [
            models.UniqueConstraint(fields=('user', 'project'), name='unique_user_project_participation')
        ]
