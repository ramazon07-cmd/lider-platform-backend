from django.db import models
from apps.common.models import TimeStampedModel


class Region(TimeStampedModel):
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=20, unique=True)

    class Meta:
        ordering = ('name',)

    def __str__(self):
        return self.name


class District(TimeStampedModel):
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='districts')
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=30, unique=True)

    class Meta:
        ordering = ('name',)
        constraints = [
            models.UniqueConstraint(fields=('region', 'name'), name='unique_district_name_per_region')
        ]

    def __str__(self):
        return f'{self.name}, {self.region.name}'
