from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.notifications.services import create_notification
from apps.participations.models import Participation
from .models import ApplicationStatusHistory, ProjectApplication


def _change_status(application, *, status, reviewer, note=''):
    previous = application.status
    application.status = status
    application.reviewed_by = reviewer
    application.reviewed_at = timezone.now()
    if status == ProjectApplication.Status.REJECTED:
        application.rejection_reason = note
    application.save(update_fields=('status', 'reviewed_by', 'reviewed_at', 'rejection_reason', 'updated_at'))
    ApplicationStatusHistory.objects.create(
        application=application,
        from_status=previous,
        to_status=status,
        changed_by=reviewer,
        note=note,
    )


@transaction.atomic
def approve_application(*, application, reviewer):
    application = ProjectApplication.objects.select_for_update().select_related('project', 'user').get(pk=application.pk)
    if application.status not in {ProjectApplication.Status.SUBMITTED, ProjectApplication.Status.UNDER_REVIEW}:
        raise ValidationError('Faqat yangi yoki ko\'rib chiqilayotgan arizani tasdiqlash mumkin.')
    approved_count = Participation.objects.filter(
        project=application.project,
        status__in=(Participation.Status.SELECTED, Participation.Status.ACTIVE, Participation.Status.COMPLETED),
    ).count()
    if approved_count >= application.project.volunteer_limit:
        raise ValidationError('Volontyorlar limiti to\'lgan.')
    _change_status(application, status=ProjectApplication.Status.APPROVED, reviewer=reviewer)
    participation, _ = Participation.objects.get_or_create(
        application=application,
        defaults={'user': application.user, 'project': application.project},
    )
    create_notification(
        user=application.user,
        title='Arizangiz tasdiqlandi',
        message=f'“{application.project.title}” loyihasidagi arizangiz tasdiqlandi.',
        notification_type='APPLICATION_APPROVED',
    )
    return application, participation


@transaction.atomic
def reject_application(*, application, reviewer, reason):
    application = ProjectApplication.objects.select_for_update().select_related('project', 'user').get(pk=application.pk)
    if application.status not in {ProjectApplication.Status.SUBMITTED, ProjectApplication.Status.UNDER_REVIEW}:
        raise ValidationError('Bu arizani rad etib bo\'lmaydi.')
    _change_status(application, status=ProjectApplication.Status.REJECTED, reviewer=reviewer, note=reason)
    create_notification(
        user=application.user,
        title='Ariza bo\'yicha javob',
        message=f'“{application.project.title}” loyihasidagi arizangiz rad etildi.',
        notification_type='APPLICATION_REJECTED',
    )
    return application
