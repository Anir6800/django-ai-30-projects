from common import L18, rest
from text import K


def code(o):
    o = K.ops(o)
    rest(o)
    o.write("notebook/api/serializers.py", '''
from rest_framework import serializers

from notebook.models import Ingredient, PlannedMeal, Recipe, ShoppingItem, ShoppingList


class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ["name", "amount", "unit"]


class RecipeSerializer(serializers.ModelSerializer):
    ingredients = IngredientSerializer(many=True, read_only=True)

    class Meta:
        model = Recipe
        fields = ["id", "title", "meal", "servings", "minutes", "steps", "ingredients"]


class PlannedMealSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlannedMeal
        fields = ["id", "date", "meal", "recipe", "servings"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Users can plan only sample recipes and their own recipes.
        self.fields["recipe"].queryset = Recipe.objects.visible_to(self.context["request"].user)


class ShoppingItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShoppingItem
        fields = ["name", "amount", "done"]


class ShoppingListSerializer(serializers.ModelSerializer):
    items = ShoppingItemSerializer(many=True, read_only=True)

    class Meta:
        model = ShoppingList
        fields = ["id", "week", "finished", "items"]
''')
    o.write("notebook/api/views.py", '''
from rest_framework import viewsets

from notebook.models import Recipe

from .serializers import PlannedMealSerializer, RecipeSerializer, ShoppingListSerializer


class RecipeViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RecipeSerializer

    def get_queryset(self):
        return Recipe.objects.visible_to(self.request.user).prefetch_related("ingredients")


class PlannedMealViewSet(viewsets.ModelViewSet):
    serializer_class = PlannedMealSerializer

    def get_queryset(self):
        return self.request.user.planned_meals.all()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ShoppingListViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ShoppingListSerializer

    def get_queryset(self):
        return self.request.user.shopping_lists.prefetch_related("items")
''')
    o.write("notebook/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("recipes", views.RecipeViewSet, basename="api-recipe")
router.register("plan", views.PlannedMealViewSet, basename="api-plan")
router.register("shopping", views.ShoppingListViewSet, basename="api-shopping")

urlpatterns = router.urls
''')


LESSON = K.lesson(L18,
    analogy="The website is the decorated plate. The API is a steel tiffin with only the food inside. A phone app can take the tiffin and serve it on its own plate.",
    code=[("notebook/api/serializers.py", "class RecipeSerializer", 6, "A recipe with its rows", ["One serializer can use another one.", "`many=True` because a recipe has many ingredients."]),
          ("notebook/api/views.py", "class PlannedMealViewSet", 8, "Read, add, change, delete", ["Only the user's own meals are returned.", "The owner comes from the login, never from the data."]),
          ("notebook/api/urls.py", "router = ", 6, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
    expected=["`/api/recipes/` returns recipes with their ingredients", "Sending date, meal, recipe and servings to `/api/plan/` plans a meal", "Guests get `403 Forbidden`"],
    mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
              ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
              ("`Invalid pk - object does not exist`", "Use the number of a sample recipe or your own recipe.")],
    task=["Install Django REST Framework.", "Create a read-only API for recipes with ingredients.", "Create an API to add, change and delete planned meals.", "Allow only logged-in users."],
    done=["/api/recipes/ shows JSON after login", "A POST to /api/plan/ adds a meal to your week"],
    quiz=[("In which format does our API send data?", "JSON"),
          ("What does perform_create do here?", "It saves the logged-in user as the owner."),
          ("What does a guest get from our API?", "403 Forbidden.")])
