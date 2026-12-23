from django.contrib import admin

from .models import FoodProfile, FoodSearch, Ingredient, Recipe


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "diet", "allergens"]
    list_filter = ["category", "diet"]
    search_fields = ["name", "aliases"]


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ["title", "diet", "minutes", "owner"]
    list_filter = ["diet"]
    search_fields = ["title", "ingredients"]


@admin.register(FoodProfile)
class FoodProfileAdmin(admin.ModelAdmin):
    list_display = ["owner", "diet"]


@admin.register(FoodSearch)
class FoodSearchAdmin(admin.ModelAdmin):
    list_display = ["ingredients", "owner", "best_score", "idea_source", "created_at"]
