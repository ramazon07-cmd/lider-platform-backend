from django.utils import timezone
from rest_framework import serializers
from .models import Project, ProjectQuestion


class ProjectQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectQuestion
        fields = ('id', 'text', 'answer_type', 'choices', 'is_required', 'order')
        read_only_fields = ('id',)


class ProjectSerializer(serializers.ModelSerializer):
    questions = ProjectQuestionSerializer(many=True, required=False)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    region_name = serializers.CharField(source='region.name', read_only=True)
    district_name = serializers.CharField(source='district.name', read_only=True)
    applicants_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Project
        fields = (
            'id', 'organization', 'organization_name', 'title', 'slug', 'short_description',
            'description', 'cover_image', 'application_deadline', 'event_start', 'event_end',
            'region', 'district', 'address', 'latitude', 'longitude', 'volunteer_limit',
            'points', 'requirements', 'status', 'is_premium_only', 'created_by',
            'questions', 'created_at', 'updated_at', 'applicants_count', 'region_name', 'district_name'
        )
        read_only_fields = ('id', 'slug', 'created_by', 'created_at', 'updated_at')

    def validate(self, attrs):
        region = attrs.get('region', getattr(self.instance, 'region', None))
        district = attrs.get('district', getattr(self.instance, 'district', None))
        deadline = attrs.get('application_deadline', getattr(self.instance, 'application_deadline', None))
        start = attrs.get('event_start', getattr(self.instance, 'event_start', None))
        end = attrs.get('event_end', getattr(self.instance, 'event_end', None))
        if district and region and district.region_id != region.id:
            raise serializers.ValidationError({'district': 'Tuman tanlangan viloyatga tegishli emas.'})
        if deadline and start and deadline > start:
            raise serializers.ValidationError({'application_deadline': 'Ariza muddati tadbir boshlanishidan oldin bo\'lishi kerak.'})
        if start and end and start >= end:
            raise serializers.ValidationError({'event_end': 'Tugash vaqti boshlanish vaqtidan keyin bo\'lishi kerak.'})
        return attrs

    def create(self, validated_data):
        questions = validated_data.pop('questions', [])
        project = Project.objects.create(**validated_data)
        ProjectQuestion.objects.bulk_create([ProjectQuestion(project=project, **item) for item in questions])
        return project

    def update(self, instance, validated_data):
        questions = validated_data.pop('questions', None)
        instance = super().update(instance, validated_data)
        if questions is not None:
            instance.questions.all().delete()
            ProjectQuestion.objects.bulk_create([ProjectQuestion(project=instance, **item) for item in questions])
        return instance
