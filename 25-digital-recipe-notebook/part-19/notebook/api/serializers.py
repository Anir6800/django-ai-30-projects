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
