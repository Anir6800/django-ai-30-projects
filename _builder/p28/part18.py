import kit
from text import k

def code(o):
    kit.api(k.ops(o), '''
from datetime import timedelta

from rest_framework import serializers

from parking.models import Booking, ParkingArea, Vehicle
from parking.services.availability import this_hour


class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParkingArea
        fields = ["id", "name", "address", "lat", "lng", "price_per_hour",
                  "car_slots", "bike_slots"]


class PeriodSerializer(serializers.Serializer):
    """Checks vehicle and time. Search and booking both need them."""
    vehicle = serializers.ChoiceField(choices=Vehicle.choices)
    start = serializers.DateTimeField()
    hours = serializers.IntegerField(min_value=1, max_value=12)

    def validate_start(self, start):
        if start.minute or start.second or start.microsecond:
            raise serializers.ValidationError("Use a full hour, for example 14:00.")
        if not this_hour() <= start <= this_hour() + timedelta(days=30):
            raise serializers.ValidationError("Choose a time in the next 30 days.")
        return start

    def validate(self, data):
        data["end"] = data["start"] + timedelta(hours=data.pop("hours"))
        return data


class FreeSerializer(PeriodSerializer):
    """Checks the address of /api/areas/free/."""
    lat = serializers.FloatField(min_value=-90, max_value=90)
    lng = serializers.FloatField(min_value=-180, max_value=180)
    max_km = serializers.FloatField(min_value=1, max_value=50, default=5)


class NewBookingSerializer(PeriodSerializer):
    area = serializers.PrimaryKeyRelatedField(queryset=ParkingArea.objects.all())
    vehicle_number = serializers.RegexField(r"^[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{4}$")


class BookingSerializer(serializers.ModelSerializer):
    slot = serializers.StringRelatedField()
    state = serializers.ReadOnlyField()

    class Meta:
        model = Booking
        fields = ["id", "slot", "start", "end", "vehicle_number", "price", "state"]
''', '''
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from parking.models import ParkingArea
from parking.services.availability import book
from parking.services.nearby import find_areas

from .serializers import AreaSerializer, BookingSerializer, FreeSerializer, NewBookingSerializer


class AreaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ParkingArea.objects.all()
    serializer_class = AreaSerializer

    @action(detail=False)
    def free(self, request):
        """GET /api/areas/free/?lat=23&lng=72.5&vehicle=car&start=2030-01-31T10:00&hours=2"""
        search = FreeSerializer(data=request.query_params)
        search.is_valid(raise_exception=True)
        return Response([
            {"area": AreaSerializer(result["area"]).data,
             "km": result["km"], "free": result["free"]}
            for result in find_areas(**search.validated_data)
        ])


class BookingViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BookingSerializer

    def get_queryset(self):
        return self.request.user.bookings.select_related("slot__area")

    def get_serializer_class(self):
        return NewBookingSerializer if self.action == "create" else BookingSerializer

    def create(self, request):
        new = NewBookingSerializer(data=request.data)
        new.is_valid(raise_exception=True)
        booking = book(request.user, **new.validated_data)
        if booking is None:
            return Response({"detail": "No slot is free."}, status=status.HTTP_409_CONFLICT)
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)
''', [("areas", "AreaViewSet"), ("bookings", "BookingViewSet")])

LESSON = k.t(kit.lesson18(
    analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
    code=[("parking/api/serializers.py", "def validate_start", 6, "Check the time", ["Our slots start at full hours only.", "`ValidationError` becomes a `400` answer with a clear text."]),
          ("parking/api/views.py", "    @action(detail=False)", 10, "Free slots in the API", ["The values in the address are checked first.", "It uses the same `find_areas` as the web page."]),
          ("parking/api/views.py", "    def create", 7, "Book with the API", ["It uses the same safe `book` function.", "`409 Conflict` means: somebody else has the slot."])],
    expected=["`/api/areas/` returns parking areas as JSON", "`/api/bookings/` returns only your own bookings", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`400` with `Use a full hour`", "Send a start time such as `T14:00`, not `T14:20`.")],
    task=["Install Django REST Framework.", "Create a read-only API for parking areas.", "Add a search for free slots and a booking API.", "Allow only logged-in users."],
    done=["/api/areas/ shows JSON after login", "A POST to /api/bookings/ creates a booking"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why reuse book in the API?", "The overlap rule stays in one place, so it cannot be forgotten.")]))
