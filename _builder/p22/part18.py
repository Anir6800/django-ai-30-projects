from common import api_settings, lesson18
from text import P

def code(o):
    api_settings(o, P)
    o.write("market/api/serializers.py", '''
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
''')
    o.replace("market/models.py", '''    text = models.CharField(max_length=80)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
''', '''    text = models.CharField(max_length=80)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.sender}: {self.text}"
''')
    o.write("market/api/views.py", '''
from rest_framework import mixins, viewsets
from rest_framework.exceptions import ValidationError

from market.models import Offer, Product
from market.services import offers as offer_rules

from .serializers import OfferSerializer, ProductSerializer


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.exclude(status="sold").select_related("category", "owner")
    serializer_class = ProductSerializer


class OfferViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = OfferSerializer

    def get_queryset(self):
        offers = Offer.objects.for_user(self.request.user).select_related("buyer")
        return offers.prefetch_related("steps__sender")

    def perform_create(self, serializer):
        data = serializer.validated_data
        try:
            serializer.instance = offer_rules.make_offer(
                self.request.user, data["product"], data["amount"])
        except offer_rules.OfferError as error:
            raise ValidationError({"amount": [str(error)]})
''')
    o.write("market/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("products", views.ProductViewSet)
router.register("offers", views.OfferViewSet, basename="api-offer")

urlpatterns = router.urls
''')

LESSON = lesson18(P, None,
    [("market/api/serializers.py", "    class Meta:", 5, "Choose what is public", ["`fields` decides what is visible in the API.", "The contact of the seller is not in the list."]),
     ("market/api/views.py", "        try:", 5, "The same rules as the web page", ["`make_offer` checks the product and the amount.", "A broken rule becomes a `400 Bad Request` with a clear text."]),
     ("market/api/urls.py", "router = ", 5, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    ["`/api/products/` returns products with their fair price as JSON", "Sending a product number and an amount to `/api/offers/` creates an offer", "Guests get `403 Forbidden`"],
    ["Install Django REST Framework.", "Create a read-only API for products with the fair price.", "Create an API that lists and makes offers.", "Allow only logged-in users and keep the contact secret."],
    ["/api/products/ shows JSON after login", "An offer that is too high gives a 400 error"])
