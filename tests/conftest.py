import pytest
from django.utils import timezone

from apps.geography.models import District, Region
from apps.organizations.models import Organization
from apps.projects.models import Project
from apps.users.models import User


@pytest.fixture
def region(db):
    return Region.objects.create(name='Sirdaryo viloyati', code='SIR')


@pytest.fixture
def district(region):
    return District.objects.create(region=region, name='Yangiyer shahri', code='SIR-YAN')


@pytest.fixture
def user(db, region, district):
    return User.objects.create_user(
        email='user@example.com',
        password='StrongPass123!',
        first_name='Ramazon',
        region=region,
        district=district,
    )


@pytest.fixture
def manager(db):
    return User.objects.create_user(email='manager@example.com', password='StrongPass123!')


@pytest.fixture
def organization(manager):
    return Organization.objects.create(name='Test Organization', owner=manager)


@pytest.fixture
def project(organization, manager, region, district):
    now = timezone.now()
    return Project.objects.create(
        organization=organization,
        title='Yosh liderlar volontyorligi',
        description='Test loyiha',
        application_deadline=now + timezone.timedelta(days=5),
        event_start=now + timezone.timedelta(days=7),
        event_end=now + timezone.timedelta(days=8),
        region=region,
        district=district,
        address='Yangiyer',
        volunteer_limit=10,
        points=500,
        status=Project.Status.PUBLISHED,
        created_by=manager,
    )
