from django.shortcuts import get_object_or_404
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from lostfound.models import Claim, Item, Place
from lostfound.services.claims import make_claim
from lostfound.services.matcher import find_matches

from .serializers import ClaimSerializer, ItemSerializer, PlaceSerializer


class PlaceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Place.objects.all()
    serializer_class = PlaceSerializer


class ItemViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Item.objects.filter(returned=False).select_related("place")
    serializer_class = ItemSerializer

    @action(detail=True)
    def matches(self, request, pk=None):
        """/api/items/5/matches/ works only for your own items."""
        item = get_object_or_404(Item, pk=pk, owner=request.user)
        found = find_matches(item, self.get_queryset().exclude(owner=request.user))[:5]
        return Response([
            {**match, "item": self.get_serializer(match["item"]).data} for match in found
        ])


class ClaimViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = ClaimSerializer

    def get_queryset(self):
        return Claim.objects.for_user(self.request.user)

    def perform_create(self, serializer):
        serializer.instance = make_claim(self.request.user, **serializer.validated_data)
