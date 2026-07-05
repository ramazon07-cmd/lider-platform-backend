import pytest
from rest_framework.test import APIClient

from apps.applications.models import ProjectApplication
from apps.participations.models import Participation


@pytest.mark.django_db
def test_application_approve_and_complete(user, manager, project):
    client = APIClient()
    client.force_authenticate(user)
    response = client.post('/api/v1/applications/', {
        'project': project.id,
        'motivation': 'Jamiyatga yordam bermoqchiman.',
        'experience': 'Maktab loyihalari.',
    }, format='json')
    assert response.status_code == 201, response.data
    application_id = response.data['id']

    duplicate = client.post('/api/v1/applications/', {
        'project': project.id,
        'motivation': 'Ikkinchi ariza',
    }, format='json')
    assert duplicate.status_code == 400

    client.force_authenticate(manager)
    approved = client.post(f'/api/v1/applications/{application_id}/approve/', {}, format='json')
    assert approved.status_code == 200, approved.data
    participation_id = approved.data['participation_id']

    completed = client.post(f'/api/v1/participations/{participation_id}/complete/', {}, format='json')
    assert completed.status_code == 200, completed.data

    user.refresh_from_db()
    participation = Participation.objects.get(pk=participation_id)
    assert user.total_points == project.points
    assert participation.status == Participation.Status.COMPLETED
    assert ProjectApplication.objects.get(pk=application_id).status == ProjectApplication.Status.APPROVED


@pytest.mark.django_db
def test_user_cannot_approve_own_application(user, project):
    application = ProjectApplication.objects.create(
        user=user,
        project=project,
        motivation='Test',
    )
    client = APIClient()
    client.force_authenticate(user)
    response = client.post(f'/api/v1/applications/{application.id}/approve/', {}, format='json')
    assert response.status_code == 403
