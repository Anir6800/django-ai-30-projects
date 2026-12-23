import kit
from text import k

def code(o):
    kit.api(k.ops(o), '''
from rest_framework import serializers

from services_app.models import Booking, Provider
from services_app.services.booking import is_busy


class ProviderSerializer(serializers.ModelSerializer):
    """The phone number is private, so it is not here."""
    area = serializers.StringRelatedField()
    average_stars = serializers.ReadOnlyField()

    class Meta:
        model = Provider
        fields = ["id", "name", "category", "area", "rate", "experience", "about",
                  "average_stars"]


class NearbySerializer(serializers.Serializer):
    """Checks the address of /api/providers/nearby/."""
    lat = serializers.FloatField(min_value=-90, max_value=90)
    lng = serializers.FloatField(min_value=-180, max_value=180)
    max_km = serializers.FloatField(min_value=1, max_value=50, default=10)
    category = serializers.CharField(default="", allow_blank=True)


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ["id", "provider", "date", "hour", "message", "status", "phone"]
        read_only_fields = ["status"]

    def validate(self, data):
        if data["provider"].owner == self.context["request"].user:
            raise serializers.ValidationError("You cannot book yourself.")
        if data["date"] < timezone.localdate():
            raise serializers.ValidationError("Please choose today or a later date.")
        if is_busy(data["provider"], data["date"], data.get("hour", 10)):
            raise serializers.ValidationError("This time is already taken.")
        return data
'''.replace("from rest_framework import serializers\n", "from django.utils import timezone\nfrom rest_framework import serializers\n", 1), '''
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from services_app.models import Provider
from services_app.services.booking import first_status
from services_app.services.nearby import find_nearby

from .serializers import BookingSerializer, NearbySerializer, ProviderSerializer


class ProviderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Provider.objects.select_related("area").prefetch_related("reviews")
    serializer_class = ProviderSerializer

    @action(detail=False)
    def nearby(self, request):
        """GET /api/providers/nearby/?lat=23.03&lng=72.56"""
        search = NearbySerializer(data=request.query_params)
        search.is_valid(raise_exception=True)
        return Response([
            {"provider": ProviderSerializer(result["provider"]).data,
             "km": result["km"], "score": result["score"]}
            for result in find_nearby(**search.validated_data)
        ])


class BookingViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = BookingSerializer

    def get_queryset(self):
        return self.request.user.bookings.select_related("provider")

    def perform_create(self, serializer):
        provider = serializer.validated_data["provider"]
        serializer.save(customer=self.request.user, status=first_status(provider))
''', [("providers", "ProviderViewSet"), ("bookings", "BookingViewSet")])

LESSON = k.t(kit.lesson18(
    analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
    code=[("services_app/api/serializers.py", "class ProviderSerializer", 9, "Object to JSON", ["`fields` decides what is visible in the API.", "The phone number is not in the list."]),
          ("services_app/api/views.py", "    @action(detail=False)", 10, "Nearby search in the API", ["The numbers in the address are checked first.", "It uses the same `find_nearby` as the web page."]),
          ("services_app/api/urls.py", "router = ", 5, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/providers/` returns providers as JSON, without phone numbers", "`/api/providers/nearby/?lat=23.03&lng=72.56` returns distance and score", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("Private fields are visible in the JSON", "Never use `fields = \"__all__\"` for personal data.")],
    task=["Install Django REST Framework.", "Create a read-only API for providers.", "Add a nearby search and a booking API.", "Allow only logged-in users."],
    done=["/api/providers/ shows JSON after login", "A POST to /api/bookings/ creates a booking"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why reuse find_nearby in the API?", "One place for the logic means fewer bugs.")]))
