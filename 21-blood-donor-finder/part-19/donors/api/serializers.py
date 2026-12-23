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
