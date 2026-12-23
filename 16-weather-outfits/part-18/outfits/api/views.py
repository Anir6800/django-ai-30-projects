from rest_framework import mixins, viewsets

from outfits.models import City, ClothingItem
from outfits.services.make_plan import make_plan

from .serializers import CitySerializer, ItemSerializer, PlanSerializer


class ItemViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ItemSerializer

    def get_queryset(self):
        return ClothingItem.objects.visible_to(self.request.user)


class CityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = City.objects.all()
    serializer_class = CitySerializer


class PlanViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                  viewsets.ReadOnlyModelViewSet):
    serializer_class = PlanSerializer

    def get_queryset(self):
        return self.request.user.plans.all()

    def perform_create(self, serializer):
        serializer.instance = make_plan(self.request.user, **serializer.validated_data)
