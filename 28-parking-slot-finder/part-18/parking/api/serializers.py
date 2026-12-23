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
