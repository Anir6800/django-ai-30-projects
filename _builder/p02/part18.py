from common import api_settings, lesson18
from text import P

def code(o):
    api_settings(o, P)
    o.write("lostfound/api/serializers.py", '''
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
''')
    o.write("lostfound/api/views.py", '''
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
''')
    o.write("lostfound/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("places", views.PlaceViewSet)
router.register("items", views.ItemViewSet)
router.register("claims", views.ClaimViewSet, basename="api-claim")

urlpatterns = router.urls
''')

LESSON = lesson18(P, None,
    [("lostfound/api/serializers.py", "class ItemSerializer", 6, "Object to JSON", ["`fields` decides what is visible in the API.", "The contact is private, so it is not in the list."]),
     ("lostfound/api/views.py", "    @action", 8, "An extra address for matches", ["`@action` adds `/api/items/5/matches/`.", "It uses the same `find_matches` as the web page.", "The search includes the owner, so other users get a 404."]),
     ("lostfound/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    ["`/api/items/` returns items as JSON, without any contact", "`/api/items/5/matches/` returns the matches of your own item number 5", "Guests get `403 Forbidden`"],
    ["Install Django REST Framework.", "Create read-only APIs for places and items.", "Create an API for the matches of one item.", "Create an API to list and send claims."],
    ["/api/items/ shows JSON after login", "No contact detail is in the JSON"])
