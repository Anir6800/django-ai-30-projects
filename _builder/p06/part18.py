from common import api_settings, lesson18
from text import P

def code(o):
    api_settings(o, P)
    o.write("plantcare/api/serializers.py", '''
from rest_framework import serializers

from plantcare.models import Checkup, Crop, Disease, LeafPhoto


class CropSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crop
        fields = ["id", "name", "local_name"]


class DiseaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disease
        fields = ["id", "crop", "name", "main_sign", "signs", "care"]


class CheckupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Checkup
        fields = ["id", "leaf", "sign", "confidence", "shares", "diseases",
                  "advice", "advice_source", "created_at"]
        read_only_fields = ["sign", "confidence", "shares", "diseases", "advice", "advice_source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can check only their own photos.
        self.fields["leaf"].queryset = LeafPhoto.objects.filter(owner=self.context["request"].user)
''')
    o.write("plantcare/api/views.py", '''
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
''')
    o.write("plantcare/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("crops", views.CropViewSet)
router.register("diseases", views.DiseaseViewSet, basename="api-disease")
router.register("checkups", views.CheckupViewSet, basename="api-checkup")

urlpatterns = router.urls
''')

LESSON = lesson18(P, None,
    [("plantcare/api/serializers.py", "class DiseaseSerializer", 4, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
     ("plantcare/api/views.py", "class CheckupViewSet", 9, "List, open, create, delete", ["Only the user's own results are returned.", "It uses the same `run_checkup` as the web page."]),
     ("plantcare/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    ["`/api/diseases/` returns diseases as JSON", "Sending a leaf number to `/api/checkups/` creates a result", "Guests get `403 Forbidden`"],
    ["Install Django REST Framework.", "Create read-only APIs for crops and diseases.", "Create an API that checks a leaf and saves the result.", "Allow only logged-in users."],
    ["/api/diseases/ shows JSON after login", "A POST to /api/checkups/ creates a new result"])
