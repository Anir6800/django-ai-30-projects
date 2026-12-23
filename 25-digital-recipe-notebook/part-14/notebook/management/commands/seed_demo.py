"""Adds sample recipes. Safe to run many times."""
from django.core.management.base import BaseCommand

from notebook.models import Ingredient, Recipe

# title, meal, servings, minutes, ingredients (amount unit name), steps
RECIPES = [
    ("Vegetable Pulao", "lunch", 3, 30,
     "1.5 cup rice; 1 piece onion; 1 piece carrot; 0.5 cup peas; 1 tsp cumin; 2 tbsp oil; 1 tsp salt",
     "Wash the rice.; Heat oil and add cumin and onion.; Add vegetables and cook for 3 minutes.; Add rice, salt and 3 cups of water. Cover and cook until soft."),
    ("Dal Tadka", "dinner", 4, 35,
     "1 cup toor dal; 1 piece onion; 2 piece tomato; 4 piece garlic clove; 1 tsp cumin; 0.5 tsp turmeric; 1 tbsp oil; 1 tsp salt",
     "Pressure cook the dal with turmeric.; Heat oil and add cumin and garlic.; Add onion and tomatoes and cook until soft.; Mix with the dal and boil for 5 minutes."),
    ("Kanda Poha", "breakfast", 2, 20,
     "2 cup poha; 1 piece onion; 2 tbsp peanuts; 1 piece green chilli; 0.5 tsp turmeric; 1 tbsp oil; 0.5 tsp salt; 1 piece lemon",
     "Wash the poha and let the water drain.; Fry the peanuts and onion in oil.; Add chilli, turmeric, salt and poha.; Mix gently and add lemon juice."),
    ("Paneer Bhurji", "dinner", 2, 20,
     "200 g paneer; 1 piece onion; 1 piece tomato; 1 piece green chilli; 1 tbsp oil; 0.5 tsp salt",
     "Crumble the paneer.; Cook onion and chilli in oil.; Add tomato and salt and cook until soft.; Add paneer and mix for 3 minutes."),
    ("Lemon Rice", "lunch", 2, 20,
     "1 cup rice; 1 piece lemon; 2 tbsp peanuts; 1 tsp mustard seeds; 0.5 tsp turmeric; 1 tbsp oil; 0.5 tsp salt",
     "Cook the rice and let it cool.; Fry peanuts and mustard seeds in oil.; Add turmeric, salt and rice.; Turn off the heat and add lemon juice."),
    ("Rava Upma", "breakfast", 2, 20,
     "1 cup rava; 1 piece onion; 1 piece carrot; 1 tsp mustard seeds; 1 piece green chilli; 2 tbsp oil; 0.5 tsp salt",
     "Roast the rava on low heat.; Cook mustard seeds, onion, chilli and carrot in oil.; Add 2 cups of water and salt and boil.; Add rava slowly while mixing."),
    ("Masala Omelette", "breakfast", 1, 10,
     "2 piece egg; 0.5 piece onion; 0.5 piece tomato; 1 tsp oil; 0.25 tsp salt",
     "Beat the eggs with salt.; Add chopped onion and tomato.; Cook both sides in a hot oiled pan until fully set."),
    ("Chana Masala", "dinner", 4, 40,
     "250 g chickpeas; 2 piece onion; 2 piece tomato; 6 piece garlic clove; 1 tsp cumin; 2 tbsp oil; 1 tsp salt",
     "Soak the chickpeas overnight and boil until soft.; Cook cumin, onion and garlic in oil.; Add tomato and salt and cook until soft.; Add chickpeas and cook for 15 minutes."),
    ("Mango Lassi", "snack", 2, 5,
     "1 piece mango; 250 ml yogurt; 100 ml milk; 1 tbsp sugar",
     "Cut the mango.; Blend everything until smooth.; Serve cold."),
    ("Home Style Chicken Curry", "dinner", 4, 45,
     "0.5 kg chicken; 2 piece onion; 2 piece tomato; 6 piece garlic clove; 0.5 tsp turmeric; 3 tbsp oil; 1 tsp salt",
     "Cook the onion in oil until brown.; Add garlic and tomatoes and cook until soft.; Add chicken, turmeric and salt.; Add 1 cup of water, cover and cook until the chicken has no pink inside."),
]


class Command(BaseCommand):
    help = "Add sample recipes"

    def handle(self, *args, **options):
        for title, meal, servings, minutes, ingredients, steps in RECIPES:
            recipe, created = Recipe.objects.get_or_create(title=title, owner=None, defaults={
                "meal": meal, "servings": servings, "minutes": minutes,
                "steps": steps.replace("; ", "\n"),
            })
            if created:
                for item in ingredients.split("; "):
                    amount, unit, name = item.split(" ", 2)
                    Ingredient.objects.create(recipe=recipe, name=name, amount=amount, unit=unit)
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Recipe.objects.count()} recipes, {Ingredient.objects.count()} ingredient rows"
        ))
