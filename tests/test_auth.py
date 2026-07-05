import pytest
from rest_framework.test import APIClient
from apps.users.models import User


@pytest.mark.django_db
def test_register_and_login(region, district):
    client = APIClient()
    payload = {
        'email': 'new@example.com',
        'password': 'VeryStrongPass123!',
        'password_confirm': 'VeryStrongPass123!',
        'first_name': 'Ali',
        'last_name': 'Valiyev',
        'region': region.id,
        'district': district.id,
    }
    response = client.post('/api/v1/auth/register/', payload, format='json')
    assert response.status_code == 201
    assert User.objects.filter(email='new@example.com').exists()

    login = client.post('/api/v1/auth/login/', {
        'email': 'new@example.com',
        'password': 'VeryStrongPass123!',
    }, format='json')
    assert login.status_code == 200
    assert 'access' in login.data and 'refresh' in login.data
