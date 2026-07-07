from rest_framework import serializers
from apps.users.models import User
from .models import PointTransaction


class PointTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PointTransaction
        fields = (
            'id', 'amount', 'balance_after', 'transaction_type', 'description',
            'created_by', 'created_at'
        )


class LeaderboardUserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    region_name = serializers.CharField(source='region.name', read_only=True)
    completed_projects = serializers.IntegerField(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'full_name', 'avatar', 'region_name', 'total_points', 'completed_projects')

    def get_full_name(self, obj) -> str:
        return obj.get_full_name() or obj.email.split('@')[0]
