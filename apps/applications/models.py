from django.conf import settings
from django.db import models

from apps.common.models import TimeStampedModel


class ProjectApplication(TimeStampedModel):
    class Status(models.TextChoices):
        SUBMITTED = 'SUBMITTED', 'Yuborildi'
        UNDER_REVIEW = 'UNDER_REVIEW', 'Ko\'rib chiqilmoqda'
        APPROVED = 'APPROVED', 'Tasdiqlandi'
        REJECTED = 'REJECTED', 'Rad etildi'
        CANCELLED = 'CANCELLED', 'Bekor qilindi'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='project_applications')
    project = models.ForeignKey('projects.Project', on_delete=models.CASCADE, related_name='applications')
    motivation = models.TextField()
    experience = models.TextField(blank=True)
    education_place = models.CharField(max_length=250, blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.SUBMITTED)
    priority_score = models.PositiveIntegerField(default=0)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_applications',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    class Meta:
        ordering = ('-priority_score', 'created_at')
        constraints = [
            models.UniqueConstraint(fields=('user', 'project'), name='unique_user_project_application')
        ]
        indexes = [models.Index(fields=('project', 'status', '-priority_score'))]

    def __str__(self):
        return f'{self.user} → {self.project}'


class ApplicationAnswer(TimeStampedModel):
    application = models.ForeignKey(ProjectApplication, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey('projects.ProjectQuestion', on_delete=models.PROTECT, related_name='answers')
    answer = models.JSONField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('application', 'question'), name='unique_answer_per_question')
        ]


class ApplicationStatusHistory(models.Model):
    application = models.ForeignKey(ProjectApplication, on_delete=models.CASCADE, related_name='status_history')
    from_status = models.CharField(max_length=30, blank=True)
    to_status = models.CharField(max_length=30)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('created_at',)
