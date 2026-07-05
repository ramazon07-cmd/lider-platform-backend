from rest_framework.viewsets import ReadOnlyModelViewSet
from .models import District, Region
from .serializers import DistrictSerializer, RegionSerializer
from drf_spectacular.utils import extend_schema

@extend_schema(tags=["Geography"])
class RegionViewSet(ReadOnlyModelViewSet):
    queryset = Region.objects.prefetch_related('districts')
    serializer_class = RegionSerializer
    search_fields = ('name', 'code')

@extend_schema(tags=["Geography"])
class DistrictViewSet(ReadOnlyModelViewSet):
    queryset = District.objects.select_related('region')
    serializer_class = DistrictSerializer
    filterset_fields = ('region',)
    search_fields = ('name', 'code')
