from django.contrib import admin
from .models import ApplicationAnswer, ApplicationStatusHistory, ProjectApplication

admin.site.register(ProjectApplication)
admin.site.register(ApplicationAnswer)
admin.site.register(ApplicationStatusHistory)
