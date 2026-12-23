from rest_framework import serializers

from plantcare.models import Checkup, Crop, Disease, LeafPhoto


class CropSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crop
        fields = ["id", "name", "local_name"]


class DiseaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disease
        fields = ["id", "crop", "name", "main_sign", "signs", "care"]


class CheckupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Checkup
        fields = ["id", "leaf", "sign", "confidence", "shares", "diseases",
                  "advice", "advice_source", "created_at"]
        read_only_fields = ["sign", "confidence", "shares", "diseases", "advice", "advice_source"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can check only their own photos.
        self.fields["leaf"].queryset = LeafPhoto.objects.filter(owner=self.context["request"].user)
