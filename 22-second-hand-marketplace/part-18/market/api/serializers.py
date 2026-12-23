from rest_framework import serializers

from market.models import Offer, Product
from market.services.fair_price import fair_price


class ProductSerializer(serializers.ModelSerializer):
    category = serializers.StringRelatedField()
    seller = serializers.CharField(source="owner.username", default=None)
    fair_price = serializers.SerializerMethodField()

    class Meta:
        model = Product
        # The contact is not in this list, so the API never shows it.
        fields = ["id", "title", "category", "condition", "age_years", "original_price",
                  "price", "area", "description", "status", "seller", "fair_price"]

    def get_fair_price(self, product):
        return fair_price(product, product.similar())


class OfferSerializer(serializers.ModelSerializer):
    buyer = serializers.CharField(source="buyer.username", read_only=True)
    history = serializers.StringRelatedField(source="steps", many=True, read_only=True)

    class Meta:
        model = Offer
        fields = ["id", "product", "buyer", "amount", "status",
                  "waiting_for_seller", "history", "created_at"]
        read_only_fields = ["status", "waiting_for_seller"]
