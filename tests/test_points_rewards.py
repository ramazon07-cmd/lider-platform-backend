import pytest
from rest_framework.test import APIClient

from apps.points.models import PointTransaction
from apps.points.services import change_points
from apps.rewards.models import Reward


@pytest.mark.django_db
def test_point_change_is_idempotent(user):
    first, created_first = change_points(
        user=user,
        amount=100,
        transaction_type=PointTransaction.Type.BONUS,
        description='Test bonus',
        idempotency_key='test-bonus-1',
    )
    second, created_second = change_points(
        user=user,
        amount=100,
        transaction_type=PointTransaction.Type.BONUS,
        description='Test bonus',
        idempotency_key='test-bonus-1',
    )
    user.refresh_from_db()
    assert created_first is True
    assert created_second is False
    assert first.id == second.id
    assert user.total_points == 100


@pytest.mark.django_db
def test_reward_redemption_spends_points(user):
    change_points(
        user=user,
        amount=500,
        transaction_type=PointTransaction.Type.BONUS,
        description='Start balance',
        idempotency_key='start-balance',
    )
    reward = Reward.objects.create(name='Kitob', required_points=300, stock=2)
    client = APIClient()
    client.force_authenticate(user)
    response = client.post(f'/api/v1/rewards/{reward.id}/redeem/', {
        'delivery_address': 'Yangiyer shahri',
    }, format='json')
    assert response.status_code == 201, response.data
    user.refresh_from_db()
    reward.refresh_from_db()
    assert user.total_points == 200
    assert reward.stock == 1
