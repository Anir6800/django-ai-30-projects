from rest_framework import serializers

from outfits.models import City, ClothingItem, Plan


class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClothingItem
        fields = ["id", "name", "kind", "colour", "warmth", "rain_safe", "occasions"]


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ["id", "name", "state", "latitude", "longitude"]


class PlanSerializer(serializers.ModelSerializer):
    source = serializers.ChoiceField(["live", "sample"], default="live", write_only=True)

    class Meta:
        model = Plan
        fields = ["id", "city", "occasion", "only_mine", "source",
                  "weather", "outfits", "tip", "tip_source", "created_at"]
        read_only_fields = ["weather", "outfits", "tip", "tip_source"]
