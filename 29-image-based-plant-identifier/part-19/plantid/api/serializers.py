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
