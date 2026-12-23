"""Runs one full search and saves it."""
from recipes.models import FoodProfile, FoodSearch, Ingredient, Recipe

from .finder import build_index, find_recipes, split_names
from .ideas import get_idea


def run_search(user, ingredients, max_minutes=None):
    profile, created = FoodProfile.objects.get_or_create(owner=user)
    foods = list(Ingredient.objects.all())
    recipes = Recipe.objects.visible_to(user)
    result = find_recipes(ingredients, profile, recipes, foods, max_minutes)
    idea, source = get_idea(split_names(ingredients), profile, build_index(foods))
    best = result["results"][0]["score"] if result["results"] else 0
    return FoodSearch.objects.create(
        owner=user, ingredients=ingredients, max_minutes=max_minutes,
        diet=profile.diet, allergies=profile.allergies, best_score=best,
        idea=idea, idea_source=source, **result,
    )
