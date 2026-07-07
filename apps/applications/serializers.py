from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from apps.projects.models import Project, ProjectQuestion
from apps.subscriptions.services import get_active_subscription
from .models import ApplicationAnswer, ProjectApplication


class ApplicationAnswerInputSerializer(serializers.Serializer):
    question = serializers.PrimaryKeyRelatedField(queryset=ProjectQuestion.objects.all())
    answer = serializers.JSONField()


class ApplicationAnswerSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source='question.text', read_only=True)

    class Meta:
        model = ApplicationAnswer
        fields = ('id', 'question', 'question_text', 'answer')


class ProjectApplicationSerializer(serializers.ModelSerializer):
    answers = ApplicationAnswerInputSerializer(many=True, write_only=True, required=False)
    answers_detail = ApplicationAnswerSerializer(source='answers', many=True, read_only=True)
    project_title = serializers.CharField(source='project.title', read_only=True)
    applicant_name = serializers.SerializerMethodField()
    organization_name = serializers.CharField(source='project.organization.name', read_only=True)
    event_start = serializers.DateTimeField(source='project.event_start', read_only=True)
    address = serializers.CharField(source='project.address', read_only=True)
    points = serializers.IntegerField(source='project.points', read_only=True)

    class Meta:
        model = ProjectApplication
        fields = (
            'id', 'user', 'project', 'project_title', 'applicant_name', 'motivation',
            'experience', 'education_place', 'answers', 'answers_detail', 'status',
            'priority_score', 'reviewed_by', 'reviewed_at', 'rejection_reason',
            'created_at', 'updated_at', 'organization_name', 'event_start', 'address', 'points'
        )
        read_only_fields = (
            'id', 'user', 'status', 'priority_score', 'reviewed_by', 'reviewed_at',
            'rejection_reason', 'created_at', 'updated_at'
        )

    def get_applicant_name(self, obj) -> str:
        return obj.user.get_full_name() or obj.user.email

    def validate_project(self, project):
        request = self.context['request']
        if project.status != Project.Status.PUBLISHED:
            raise serializers.ValidationError('Bu loyiha ariza qabul qilmayapti.')
        if project.application_deadline <= timezone.now():
            raise serializers.ValidationError('Ariza topshirish muddati tugagan.')
        if project.is_premium_only and not get_active_subscription(request.user):
            raise serializers.ValidationError('Bu loyiha faqat premium foydalanuvchilar uchun.')
        if ProjectApplication.objects.filter(user=request.user, project=project).exists():
            raise serializers.ValidationError('Siz bu loyihaga avval ariza yuborgansiz.')
        return project

    def validate(self, attrs):
        project = attrs['project']
        provided = {item['question'].id: item for item in attrs.get('answers', [])}
        project_questions = list(project.questions.all())
        invalid_ids = set(provided) - {q.id for q in project_questions}
        if invalid_ids:
            raise serializers.ValidationError({'answers': 'Savollardan biri ushbu loyihaga tegishli emas.'})
        missing = [q.id for q in project_questions if q.is_required and q.id not in provided]
        if missing:
            raise serializers.ValidationError({'answers': f'Majburiy savollarga javob yetishmaydi: {missing}'})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        request = self.context['request']
        answers = validated_data.pop('answers', [])
        subscription = get_active_subscription(request.user)
        priority = subscription.plan.application_priority if subscription else 0
        application = ProjectApplication.objects.create(
            user=request.user,
            priority_score=priority,
            **validated_data,
        )
        ApplicationAnswer.objects.bulk_create([
            ApplicationAnswer(application=application, question=item['question'], answer=item['answer'])
            for item in answers
        ])
        return application
