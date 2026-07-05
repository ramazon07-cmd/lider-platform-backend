from rest_framework import serializers
from .models import SubscriptionPlan, UserSubscription


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = (
            'id', 'name', 'slug', 'price', 'duration_days', 'points_multiplier',
            'unlimited_applications', 'application_priority', 'benefits', 'is_active'
        )


class UserSubscriptionSerializer(serializers.ModelSerializer):
    plan_detail = SubscriptionPlanSerializer(source='plan', read_only=True)
    is_current = serializers.BooleanField(read_only=True)

    class Meta:
        model = UserSubscription
        fields = (
            'id', 'user', 'plan', 'plan_detail', 'starts_at', 'expires_at', 'status',
            'payment_reference', 'is_current', 'created_at'
        )
        read_only_fields = ('id', 'user', 'status', 'payment_reference', 'created_at')
