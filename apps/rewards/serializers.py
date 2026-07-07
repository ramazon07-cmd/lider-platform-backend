from rest_framework import serializers
from .models import Reward, RewardRedemption


class RewardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reward
        fields = ('id', 'name', 'image', 'description', 'required_points', 'stock', 'is_active', 'category')


class RewardRedemptionSerializer(serializers.ModelSerializer):
    reward_detail = RewardSerializer(source='reward', read_only=True)

    class Meta:
        model = RewardRedemption
        fields = (
            'id', 'user', 'reward', 'reward_detail', 'points_spent', 'status',
            'delivery_address', 'rejection_reason', 'created_at'
        )
        read_only_fields = ('id', 'user', 'points_spent', 'status', 'rejection_reason', 'created_at')
