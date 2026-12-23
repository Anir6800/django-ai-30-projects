from common import L18, rest
from text import K


def code(o):
    o = K.ops(o)
    rest(o)
    o.write("recipes/api/serializers.py", '''
from rest_framework import serializers

from recipes.models import FoodSearch, Ingredient, Recipe
from recipes.services.finder import split_names


class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ["id", "name", "aliases", "category", "diet", "allergens"]


class RecipeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = ["id", "title", "diet", "minutes", "servings", "ingredients", "steps"]


class SearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodSearch
        exclude = ["owner"]
        read_only_fields = ["diet", "allergies", "best_score", "results", "hidden",
                            "not_known", "idea", "idea_source"]

    def validate_ingredients(self, text):
        if not split_names(text):
            raise serializers.ValidationError("Type at least one ingredient.")
        return text
''')
    o.write("recipes/api/views.py", '''
from rest_framework import mixins, viewsets

from recipes.models import Ingredient, Recipe
from recipes.services.search import run_search

from .serializers import IngredientSerializer, RecipeSerializer, SearchSerializer


class IngredientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer


class RecipeViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RecipeSerializer

    def get_queryset(self):
        return Recipe.objects.visible_to(self.request.user)


class SearchViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                    viewsets.ReadOnlyModelViewSet):
    serializer_class = SearchSerializer

    def get_queryset(self):
        return self.request.user.searches.all()

    def perform_create(self, serializer):
        serializer.instance = run_search(self.request.user, **serializer.validated_data)
''')
    o.write("recipes/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("ingredients", views.IngredientViewSet)
router.register("recipes", views.RecipeViewSet, basename="api-recipe")
router.register("searches", views.SearchViewSet, basename="api-search")

urlpatterns = router.urls
''')


LESSON = K.lesson(L18,
    analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
    code=[("recipes/api/serializers.py", "class RecipeSerializer", 4, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
          ("recipes/api/views.py", "class SearchViewSet", 9, "List, open, create, delete", ["Only the user's own searches are returned.", "It uses the same `run_search` as the web page."]),
          ("recipes/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/recipes/` returns recipes as JSON", "Sending ingredients to `/api/searches/` creates a result", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`429 Too Many Requests`", "We allow 60 requests per minute. Wait one minute.")],
    task=["Install Django REST Framework.", "Create read-only APIs for ingredients and recipes.", "Create an API that runs and saves a search.", "Allow only logged-in users."],
    done=["/api/recipes/ shows JSON after login", "A POST to /api/searches/ creates a new result"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why reuse run_search in the API?", "One place for the logic means the same safety rules everywhere.")])
