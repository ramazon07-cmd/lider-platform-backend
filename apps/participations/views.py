from django.db.models import Q
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from apps.applications.permissions import can_manage_project
from .models import Participation
from .serializers import ParticipationSerializer
from .services import complete_participation


@extend_schema(tags=["Participation"])
class ParticipationViewSet(viewsets.ModelViewSet):
    serializer_class = ParticipationSerializer
    permission_classes = (permissions.IsAuthenticated,)
    http_method_names = ('get', 'patch', 'post', 'head', 'options')
    filterset_fields = ('project', 'status', 'attendance_confirmed', 'task_completed')

    def get_queryset(self):
        qs = Participation.objects.select_related('application', 'user', 'project', 'project__organization', 'confirmed_by')
        user = self.request.user
        if getattr(self, 'swagger_fake_view', False) or not user.is_authenticated:
            return qs.none()
        if user.is_staff or user.role in {'MODERATOR', 'ADMIN'}:
            return qs
        return qs.filter(
            Q(user=user)
            | Q(project__organization__owner=user)
            | Q(project__organization__managers=user)
        ).distinct()

    def partial_update(self, request, *args, **kwargs):
        participation = self.get_object()
        if participation.user_id != request.user.id:
            raise PermissionDenied('Faqat o\'z ishtirokingizga isbot yuklay olasiz.')
        proof = request.data.get('completion_proof')
        if not proof:
            return Response({'completion_proof': 'Fayl kerak.'}, status=400)
        participation.completion_proof = proof
        participation.status = Participation.Status.ACTIVE
        participation.save(update_fields=('completion_proof', 'status', 'updated_at'))
        return Response(self.get_serializer(participation).data)

    @action(detail=True, methods=('post',))
    def complete(self, request, pk=None):
        participation = self.get_object()
        if not can_manage_project(request.user, participation.project):
            raise PermissionDenied('Ishtirokni tasdiqlash huquqingiz yo\'q.')
        participation = complete_participation(participation=participation, moderator=request.user)
        return Response(self.get_serializer(participation).data)
