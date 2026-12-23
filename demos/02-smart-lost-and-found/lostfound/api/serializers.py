from rest_framework import serializers

from lostfound.models import Claim, Item, Place


class PlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ["id", "name", "area"]


class ItemSerializer(serializers.ModelSerializer):
    # "contact" is private, so it is not in this list.
    class Meta:
        model = Item
        fields = ["id", "kind", "title", "category", "colour",
                  "place", "date", "description"]


class ClaimSerializer(serializers.ModelSerializer):
    class Meta:
        model = Claim
        fields = ["id", "item", "message", "score", "status", "created_at"]
        read_only_fields = ["score", "status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Users can claim only open items that belong to someone else.
        self.fields["item"].queryset = Item.objects.filter(
            returned=False, owner__isnull=False
        ).exclude(owner=user)

    def validate_item(self, item):
        if item.claims.filter(claimant=self.context["request"].user).exists():
            raise serializers.ValidationError("You already sent a claim for this item.")
        return item
