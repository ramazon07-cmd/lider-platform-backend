from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)
from rest_framework.routers import DefaultRouter

from apps.applications.views import ApplicationViewSet
from apps.geography.views import DistrictViewSet, RegionViewSet
from apps.notifications.views import NotificationViewSet
from apps.organizations.views import OrganizationViewSet
from apps.participations.views import ParticipationViewSet
from apps.points.views import LeaderboardView, PointTransactionViewSet
from apps.projects.views import ProjectViewSet
from apps.rewards.views import (
    RewardRedemptionViewSet,
    RewardViewSet,
)
from apps.subscriptions.views import (
    SubscriptionPlanViewSet,
    UserSubscriptionViewSet,
)

router = DefaultRouter()

router.register(
    'regions',
    RegionViewSet,
    basename='region',
)
router.register(
    'districts',
    DistrictViewSet,
    basename='district',
)
router.register(
    'organizations',
    OrganizationViewSet,
    basename='organization',
)
router.register(
    'projects',
    ProjectViewSet,
    basename='project',
)
router.register(
    'applications',
    ApplicationViewSet,
    basename='application',
)
router.register(
    'participations',
    ParticipationViewSet,
    basename='participation',
)
router.register(
    'points',
    PointTransactionViewSet,
    basename='point-transaction',
)
router.register(
    'rewards',
    RewardViewSet,
    basename='reward',
)
router.register(
    'reward-redemptions',
    RewardRedemptionViewSet,
    basename='reward-redemption',
)
router.register(
    'subscription-plans',
    SubscriptionPlanViewSet,
    basename='subscription-plan',
)
router.register(
    'subscriptions',
    UserSubscriptionViewSet,
    basename='subscription',
)
router.register(
    'notifications',
    NotificationViewSet,
    basename='notification',
)


def health_check(request):
    return JsonResponse({
        'status': 'ok',
        'service': 'lider-platform-api',
    })


urlpatterns = [
    path(
        'api/health/',
        health_check,
        name='health-check',
    ),
    path(
        'admin/',
        admin.site.urls,
    ),
    path(
        'api/v1/auth/',
        include('apps.users.urls'),
    ),
    path(
        'api/v1/leaderboard/',
        LeaderboardView.as_view(),
        name='leaderboard',
    ),
    path(
        'api/v1/',
        include(router.urls),
    ),
    path(
        'api/schema/',
        SpectacularAPIView.as_view(),
        name='schema',
    ),
    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(
            url_name='schema',
        ),
        name='swagger-ui',
    ),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )