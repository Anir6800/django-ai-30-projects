from django.contrib import admin

from .models import Ingredient, Recipe


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "diet", "allergens"]
    list_filter = ["category", "diet"]
    search_fields = ["name", "aliases"]


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ["title", "diet", "minutes", "created_at"]
    list_filter = ["diet"]
    search_fields = ["title", "ingredients"]
