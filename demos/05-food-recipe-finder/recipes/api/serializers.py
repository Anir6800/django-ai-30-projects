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
