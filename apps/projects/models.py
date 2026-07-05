from django.conf import settings
from django.db import models
from django.utils.text import slugify

from apps.common.models import TimeStampedModel


class Project(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Qoralama'
        PUBLISHED = 'PUBLISHED', 'E\'lon qilingan'
        APPLICATION_CLOSED = 'APPLICATION_CLOSED', 'Ariza yopilgan'
        IN_PROGRESS = 'IN_PROGRESS', 'Jarayonda'
        COMPLETED = 'COMPLETED', 'Tugallangan'
        CANCELLED = 'CANCELLED', 'Bekor qilingan'

    organization = models.ForeignKey('organizations.Organization', on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=220)
    slug = models.SlugField(max_length=240, unique=True, blank=True)
    short_description = models.CharField(max_length=300, blank=True)
    description = models.TextField()
    cover_image = models.ImageField(upload_to='projects/', blank=True)
    application_deadline = models.DateTimeField()
    event_start = models.DateTimeField()
    event_end = models.DateTimeField()
    region = models.ForeignKey('geography.Region', on_delete=models.PROTECT, related_name='projects')
    district = models.ForeignKey('geography.District', on_delete=models.PROTECT, related_name='projects')
    address = models.CharField(max_length=300)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    volunteer_limit = models.PositiveIntegerField(default=1)
    points = models.PositiveIntegerField(default=100)
    requirements = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.DRAFT)
    is_premium_only = models.BooleanField(default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='created_projects')

    class Meta:
        ordering = ('event_start',)
        indexes = [
            models.Index(fields=('status', 'application_deadline')),
            models.Index(fields=('region', 'district')),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title) or 'project'
            slug = base
            counter = 2
            while Project.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                slug = f'{base}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ProjectQuestion(TimeStampedModel):
    class AnswerType(models.TextChoices):
        TEXT = 'TEXT', 'Matn'
        LONG_TEXT = 'LONG_TEXT', 'Uzun matn'
        BOOLEAN = 'BOOLEAN', 'Ha/Yo\'q'
        CHOICE = 'CHOICE', 'Tanlov'

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='questions')
    text = models.CharField(max_length=500)
    answer_type = models.CharField(max_length=20, choices=AnswerType.choices, default=AnswerType.TEXT)
    choices = models.JSONField(default=list, blank=True)
    is_required = models.BooleanField(default=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ('order', 'id')

    def __str__(self):
        return self.text
