from rest_framework import mixins, viewsets

from travel.models import Place, Plan
from travel.services.planning import save_plan

from .serializers import PlaceSerializer, PlanSerializer, TripSerializer


class PlaceViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PlaceSerializer

    def get_queryset(self):
        return Place.objects.visible_to(self.request.user)


class TripViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                  viewsets.ReadOnlyModelViewSet):
    serializer_class = TripSerializer

    def get_queryset(self):
        return self.request.user.trips.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class PlanViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                  viewsets.ReadOnlyModelViewSet):
    serializer_class = PlanSerializer

    def get_queryset(self):
        return Plan.objects.filter(trip__owner=self.request.user)

    def perform_create(self, serializer):
        serializer.instance = save_plan(serializer.validated_data["trip"])
