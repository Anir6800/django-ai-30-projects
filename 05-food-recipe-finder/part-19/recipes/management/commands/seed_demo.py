"""Adds sample ingredients and recipes. Safe to run many times."""
from django.core.management.base import BaseCommand

from recipes.models import Ingredient, Recipe

from .seed_data import INGREDIENTS, RECIPES


def one_per_line(text):
    return "\n".join(part.strip() for part in text.split(";"))


class Command(BaseCommand):
    help = "Add sample ingredients and recipes"

    def handle(self, *args, **options):
        for line in INGREDIENTS.strip().splitlines():
            name, category, diet, allergens, aliases = [x.strip() for x in line.split("|")]
            Ingredient.objects.get_or_create(name=name, defaults={
                "category": category, "diet": diet, "allergens": allergens,
                "aliases": aliases,
            })
        for title, diet, minutes, servings, ingredients, steps in RECIPES:
            Recipe.objects.get_or_create(title=title, owner=None, defaults={
                "diet": diet, "minutes": minutes, "servings": servings,
                "ingredients": one_per_line(ingredients), "steps": one_per_line(steps),
            })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Ingredient.objects.count()} ingredients, {Recipe.objects.count()} recipes"
        ))
