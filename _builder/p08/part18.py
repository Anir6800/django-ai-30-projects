import kit
from text import k

def code(o):
    kit.api(k.ops(o), '''
from rest_framework import serializers

from travel.models import Interest, Place, Plan, Trip


class PlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ["id", "name", "city", "interest", "lat", "lng", "ticket",
                  "visit_minutes", "opens", "closes", "about"]


class TripSerializer(serializers.ModelSerializer):
    interests = serializers.MultipleChoiceField(choices=Interest.choices)

    class Meta:
        model = Trip
        fields = ["id", "city", "date", "start_time", "end_time", "budget",
                  "interests", "start_lat", "start_lng"]

    def validate_interests(self, value):
        return sorted(value)  # a list can be saved as JSON, a set cannot


class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ["id", "trip", "stops", "skipped", "total_cost", "total_km",
                  "tips", "tips_source", "created_at"]
        read_only_fields = ["stops", "skipped", "total_cost", "total_km", "tips", "tips_source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can plan only their own trips.
        self.fields["trip"].queryset = Trip.objects.filter(owner=self.context["request"].user)
''', '''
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
''', [("places", "PlaceViewSet"), ("trips", "TripViewSet"), ("plans", "PlanViewSet")])

LESSON = k.t(kit.lesson18(
    analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
    code=[("travel/api/serializers.py", "class PlaceSerializer", 5, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
          ("travel/api/views.py", "class PlanViewSet", 10, "List, open, create, delete", ["Only the user's own plans are returned.", "It uses the same `save_plan` as the web page."]),
          ("travel/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/places/` returns places as JSON", "Sending a trip number to `/api/plans/` creates a plan", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Object of type set is not JSON serializable`", "Change the set of interests to a list before saving.")],
    task=["Install Django REST Framework.", "Create a read-only API for places.", "Create an API that makes and saves a plan.", "Allow only logged-in users."],
    done=["/api/places/ shows JSON after login", "A POST to /api/plans/ creates a new plan"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why reuse save_plan in the API?", "One place for the logic means fewer bugs.")]))
