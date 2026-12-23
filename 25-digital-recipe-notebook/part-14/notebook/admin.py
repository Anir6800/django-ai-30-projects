from django.contrib import admin

from .models import Ingredient, PlannedMeal, Recipe


class IngredientInline(admin.TabularInline):
    model = Ingredient
    extra = 1


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ["title", "meal", "minutes", "owner"]
    list_filter = ["meal"]
    search_fields = ["title", "ingredients__name"]
    inlines = [IngredientInline]


@admin.register(PlannedMeal)
class PlannedMealAdmin(admin.ModelAdmin):
    list_display = ["date", "meal", "recipe", "servings", "owner"]
