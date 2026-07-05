from rest_framework.viewsets import ReadOnlyModelViewSet
from .models import District, Region
from .serializers import DistrictSerializer, RegionSerializer


class RegionViewSet(ReadOnlyModelViewSet):
    queryset = Region.objects.prefetch_related('districts')
    serializer_class = RegionSerializer
    search_fields = ('name', 'code')


class DistrictViewSet(ReadOnlyModelViewSet):
    queryset = District.objects.select_related('region')
    serializer_class = DistrictSerializer
    filterset_fields = ('region',)
    search_fields = ('name', 'code')
