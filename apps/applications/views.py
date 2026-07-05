from django.db.models import Q
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from .models import ProjectApplication
from .permissions import IsApplicationOwnerOrProjectManager, can_manage_project
from .serializers import ProjectApplicationSerializer
from .services import approve_application, reject_application


@extend_schema(tags=["Applications"])
class ApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectApplicationSerializer
    permission_classes = (permissions.IsAuthenticated, IsApplicationOwnerOrProjectManager)
    http_method_names = ('get', 'post', 'patch', 'head', 'options')
    filterset_fields = ('project', 'status')
    ordering_fields = ('created_at', 'priority_score', 'reviewed_at')

    def get_queryset(self):
        qs = ProjectApplication.objects.select_related(
            'user', 'project', 'project__organization', 'reviewed_by'
        ).prefetch_related('answers__question')
        user = self.request.user
        if getattr(self, 'swagger_fake_view', False) or not user.is_authenticated:
            return qs.none()
        if user.is_staff or user.role in {'REVIEWER', 'MODERATOR', 'ADMIN'}:
            return qs
        return qs.filter(
            Q(user=user)
            | Q(project__organization__owner=user)
            | Q(project__organization__managers=user)
        ).distinct()

    def perform_update(self, serializer):
        if serializer.instance.user_id != self.request.user.id:
            raise PermissionDenied('Faqat o\'z arizangizni o\'zgartira olasiz.')
        if serializer.instance.status != ProjectApplication.Status.SUBMITTED:
            raise PermissionDenied('Faqat yangi arizani o\'zgartirish mumkin.')
        serializer.save()

    @action(detail=True, methods=('post',))
    def approve(self, request, pk=None):
        application = self.get_object()
        if not can_manage_project(request.user, application.project):
            raise PermissionDenied('Arizani tasdiqlash huquqingiz yo\'q.')
        application, participation = approve_application(application=application, reviewer=request.user)
        return Response({
            'application': self.get_serializer(application).data,
            'participation_id': participation.id,
        })

    @action(detail=True, methods=('post',))
    def reject(self, request, pk=None):
        application = self.get_object()
        if not can_manage_project(request.user, application.project):
            raise PermissionDenied('Arizani rad etish huquqingiz yo\'q.')
        reason = request.data.get('reason', '').strip()
        if not reason:
            return Response({'reason': 'Rad etish sababi kerak.'}, status=status.HTTP_400_BAD_REQUEST)
        application = reject_application(application=application, reviewer=request.user, reason=reason)
        return Response(self.get_serializer(application).data)

    @action(detail=True, methods=('post',))
    def cancel(self, request, pk=None):
        application = self.get_object()
        if application.user_id != request.user.id:
            raise PermissionDenied('Faqat o\'z arizangizni bekor qila olasiz.')
        if application.status not in {ProjectApplication.Status.SUBMITTED, ProjectApplication.Status.UNDER_REVIEW}:
            return Response({'detail': 'Bu arizani bekor qilib bo\'lmaydi.'}, status=status.HTTP_400_BAD_REQUEST)
        application.status = ProjectApplication.Status.CANCELLED
        application.save(update_fields=('status', 'updated_at'))
        return Response(self.get_serializer(application).data)
