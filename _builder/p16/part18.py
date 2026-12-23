from common import L18, rest
from text import K


def code(o):
    o = K.ops(o)
    rest(o)
    o.write("outfits/api/serializers.py", '''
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
''')
    o.write("outfits/api/views.py", '''
from rest_framework import mixins, viewsets

from outfits.models import City, ClothingItem
from outfits.services.make_plan import make_plan

from .serializers import CitySerializer, ItemSerializer, PlanSerializer


class ItemViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ItemSerializer

    def get_queryset(self):
        return ClothingItem.objects.visible_to(self.request.user)


class CityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = City.objects.all()
    serializer_class = CitySerializer


class PlanViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                  viewsets.ReadOnlyModelViewSet):
    serializer_class = PlanSerializer

    def get_queryset(self):
        return self.request.user.plans.all()

    def perform_create(self, serializer):
        serializer.instance = make_plan(self.request.user, **serializer.validated_data)
''')
    o.write("outfits/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("items", views.ItemViewSet, basename="api-item")
router.register("cities", views.CityViewSet, basename="api-city")
router.register("plans", views.PlanViewSet, basename="api-plan")

urlpatterns = router.urls
''')


LESSON = K.lesson(L18,
    analogy="A tailor sends only the measurements to the workshop, not a photo of the customer. An API works in the same way. It sends only the useful data, and the other program decides how to show it.",
    code=[("outfits/api/serializers.py", "class ItemSerializer", 4, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
          ("outfits/api/views.py", "class PlanViewSet", 9, "Read, create, delete", ["Only the user's own plans are returned.", "Creating a plan uses the same service as the website."]),
          ("outfits/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/items/` returns clothes as JSON", "Sending city and occasion to `/api/plans/` creates a plan", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk` for the city", "Send the number of a city from `/api/cities/`.")],
    task=["Install Django REST Framework.", "Create a read-only API for clothes.", "Create a read-only API for cities.", "Create an API that makes and saves plans."],
    done=["/api/items/ shows JSON after login", "A POST to /api/plans/ creates a new plan"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why reuse make_plan in the API?", "One place for the logic means fewer bugs.")])
