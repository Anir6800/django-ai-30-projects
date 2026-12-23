from rest_framework import mixins, viewsets

from plantid.models import Identification, Plant
from plantid.services.search import run_identification

from .serializers import IdentificationSerializer, PlantSerializer


class PlantViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PlantSerializer

    def get_queryset(self):
        return Plant.objects.visible_to(self.request.user).select_related("plant_type")


class IdentificationViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                            viewsets.ReadOnlyModelViewSet):
    serializer_class = IdentificationSerializer

    def get_queryset(self):
        results = Identification.objects.filter(leaf__owner=self.request.user)
        return results.prefetch_related("matches__plant")

    def perform_create(self, serializer):
        serializer.instance = run_identification(serializer.validated_data["leaf"])
