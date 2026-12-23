import kit
from text import k

def code(o):
    kit.api(k.ops(o), '''
from rest_framework import serializers

from donors.models import Area, ContactRequest, Donor, Need


class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Area
        fields = ["id", "name", "city", "lat", "lng"]


class DonorSerializer(serializers.ModelSerializer):
    """No full name and no phone number here."""
    area = serializers.StringRelatedField()

    class Meta:
        model = Donor
        fields = ["id", "short_name", "blood_group", "area"]


class NeedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Need
        fields = ["id", "blood_group", "units", "hospital", "lat", "lng", "needed_by"]
        extra_kwargs = {
            "units": {"min_value": 1, "max_value": 10},
            "lat": {"min_value": -90, "max_value": 90},
            "lng": {"min_value": -180, "max_value": 180},
        }


class ContactRequestSerializer(serializers.ModelSerializer):
    donor = DonorSerializer()

    class Meta:
        model = ContactRequest
        fields = ["id", "need", "donor", "status", "phone", "created_at"]
''', '''
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from donors.models import Area, ContactRequest, Donor
from donors.services.contact import matches_for

from .serializers import (
    AreaSerializer, ContactRequestSerializer, DonorSerializer, NeedSerializer,
)


class AreaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Area.objects.all()
    serializer_class = AreaSerializer


class DonorViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DonorSerializer

    def get_queryset(self):
        return Donor.objects.visible_to(self.request.user).select_related("area")


class NeedViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                  viewsets.ReadOnlyModelViewSet):
    serializer_class = NeedSerializer

    def get_queryset(self):
        return self.request.user.needs.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True)
    def matches(self, request, pk=None):
        """GET /api/needs/1/matches/"""
        return Response([
            {"donor": DonorSerializer(match["donor"]).data, "km": match["km"]}
            for match in matches_for(self.get_object())
        ])


class ContactRequestViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ContactRequestSerializer

    def get_queryset(self):
        sent = ContactRequest.objects.filter(need__owner=self.request.user)
        return sent.select_related("donor__area")
''', [("areas", "AreaViewSet"), ("donors", "DonorViewSet"), ("needs", "NeedViewSet"), ("requests", "ContactRequestViewSet")])

LESSON = k.t(kit.lesson18(
    analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
    code=[("donors/api/serializers.py", "class DonorSerializer", 7, "Object to JSON, without secrets", ["`fields` decides what is visible in the API.", "The full name and the phone are not in the list."]),
          ("donors/api/views.py", "    @action(detail=True)", 7, "An extra address", ["`@action` adds `/api/needs/1/matches/`.", "It uses the same `matches_for` as the web page."]),
          ("donors/api/urls.py", "router = ", 7, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/donors/` returns donors as JSON, without phone numbers", "`/api/needs/1/matches/` returns matching donors with distance", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("Private fields are visible in the JSON", "Never use `fields = \"__all__\"` for personal data.")],
    task=["Install Django REST Framework.", "Create read-only APIs for areas and donors.", "Create an API that saves a need and shows its matches.", "Allow only logged-in users."],
    done=["/api/donors/ shows JSON after login", "The word phone is not in /api/donors/"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why do we write the fields one by one?", "So a private field is never shown by mistake.")]))
