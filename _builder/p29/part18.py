from common import api_settings, lesson18
from text import P

def code(o):
    api_settings(o, P)
    o.write("plantid/api/serializers.py", '''
from rest_framework import serializers

from plantid.models import Identification, LeafPhoto, Match, Plant


class PlantSerializer(serializers.ModelSerializer):
    plant_type = serializers.StringRelatedField()

    class Meta:
        model = Plant
        fields = ["id", "name", "local_name", "plant_type", "leaf_shape", "leaf_edge",
                  "leaf_size", "leaf_smell", "leaf_colour", "care"]


class MatchSerializer(serializers.ModelSerializer):
    plant = serializers.StringRelatedField()

    class Meta:
        model = Match
        fields = ["plant", "score", "reasons"]


class IdentificationSerializer(serializers.ModelSerializer):
    matches = MatchSerializer(many=True, read_only=True)

    class Meta:
        model = Identification
        fields = ["id", "leaf", "leaf_colour", "confidence", "matches",
                  "opinion", "opinion_source", "chosen_plant", "created_at"]
        read_only_fields = ["leaf_colour", "confidence", "opinion",
                            "opinion_source", "chosen_plant"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can search only with their own photos.
        self.fields["leaf"].queryset = LeafPhoto.objects.filter(owner=self.context["request"].user)
''')
    o.write("plantid/api/views.py", '''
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
''')
    o.write("plantid/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("plants", views.PlantViewSet, basename="api-plant")
router.register("identifications", views.IdentificationViewSet, basename="api-result")

urlpatterns = router.urls
''')

LESSON = lesson18(P, None,
    [("plantid/api/serializers.py", "class MatchSerializer", 6, "Object to JSON", ["`fields` decides what is visible in the API.", "`StringRelatedField` shows the plant name and not only its number."]),
     ("plantid/api/views.py", "class PlantViewSet", 5, "Only the user's own data", ["Every user sees shared plants and their own plants.", "`ReadOnlyModelViewSet` allows reading, not changing."]),
     ("plantid/api/urls.py", "router = ", 5, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    ["`/api/plants/` returns plants as JSON", "Sending a leaf number to `/api/identifications/` creates a result", "Guests get `403 Forbidden`"],
    ["Install Django REST Framework.", "Create a read-only API for plants.", "Create an API that finds the plant for a leaf and saves the result.", "Allow only logged-in users."],
    ["/api/plants/ shows JSON after login", "A POST to /api/identifications/ creates a new result"])
