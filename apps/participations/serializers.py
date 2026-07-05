from rest_framework import serializers
from .models import Participation


class ParticipationSerializer(serializers.ModelSerializer):
    project_title = serializers.CharField(source='project.title', read_only=True)
    user_name = serializers.SerializerMethodField()

    class Meta:
        model = Participation
        fields = (
            'id', 'application', 'user', 'user_name', 'project', 'project_title',
            'status', 'attendance_confirmed', 'task_completed', 'completion_proof',
            'certificate', 'completed_at', 'awarded_points', 'confirmed_by',
            'created_at', 'updated_at'
        )
        read_only_fields = (
            'id', 'application', 'user', 'project', 'status', 'attendance_confirmed',
            'task_completed', 'certificate', 'completed_at', 'awarded_points',
            'confirmed_by', 'created_at', 'updated_at'
        )

    def get_user_name(self, obj) -> str:
        return obj.user.get_full_name() or obj.user.email
