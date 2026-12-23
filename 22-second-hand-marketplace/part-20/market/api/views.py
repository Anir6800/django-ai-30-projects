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
