from rest_framework import mixins, viewsets

from plantcare.models import Checkup, Crop, Disease
from plantcare.services.checkup import run_checkup

from .serializers import CheckupSerializer, CropSerializer, DiseaseSerializer


class CropViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Crop.objects.all()
    serializer_class = CropSerializer


class DiseaseViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DiseaseSerializer

    def get_queryset(self):
        return Disease.objects.visible_to(self.request.user)


class CheckupViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                     viewsets.ReadOnlyModelViewSet):
    serializer_class = CheckupSerializer

    def get_queryset(self):
        return Checkup.objects.filter(leaf__owner=self.request.user)

    def perform_create(self, serializer):
        serializer.instance = run_checkup(serializer.validated_data["leaf"])
