from rest_framework import serializers
from .models import Organization


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = (
            'id', 'name', 'slug', 'description', 'logo', 'website', 'telegram_url',
            'owner', 'managers', 'is_partner', 'is_verified', 'is_active', 'created_at'
        )
        read_only_fields = ('id', 'slug', 'owner', 'is_partner', 'is_verified', 'created_at')
