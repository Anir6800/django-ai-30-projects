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
