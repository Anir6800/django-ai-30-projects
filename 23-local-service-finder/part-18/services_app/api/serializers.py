from django.utils import timezone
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
