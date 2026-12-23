from text import K


def code(o):
    o = K.ops(o)
    o.write("notebook/admin.py", '''
from django.contrib import admin

from .models import Ingredient, Recipe


class IngredientInline(admin.TabularInline):
    model = Ingredient
    extra = 1


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ["title", "meal", "servings", "minutes"]
    list_filter = ["meal"]
    search_fields = ["title", "ingredients__name"]
    inlines = [IngredientInline]
''')
    o.write("notebook/management/__init__.py", "")
    o.write("notebook/management/commands/__init__.py", "")
    o.write("notebook/management/commands/seed_demo.py", '''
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
            recipe, created = Recipe.objects.get_or_create(title=title, defaults={
                "meal": meal, "servings": servings, "minutes": minutes,
                "steps": steps.replace("; ", "\\n"),
            })
            if created:
                for item in ingredients.split("; "):
                    amount, unit, name = item.split(" ", 2)
                    Ingredient.objects.create(recipe=recipe, name=name, amount=amount, unit=unit)
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Recipe.objects.count()} recipes, {Ingredient.objects.count()} ingredient rows"
        ))
''')


LESSON = K.lesson(
    title="Admin panel and sample data",
    goal="Manage recipes with their ingredients in the admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Edit linked rows on one page", "Write a custom management command"],
    analogy="The admin panel is the kitchen drawer where the family keeps the master recipe book. Guests see only the food, but the family can open the drawer and correct a page.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Inline", "Shows the ingredient rows inside the recipe page."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("notebook/admin.py", "class IngredientInline", 11, "Recipe and ingredients together", ["`TabularInline` shows ingredients as a small table.", "`ingredients__name` searches in the linked table."]),
          ("notebook/management/commands/seed_demo.py", "if created", 4, "Text becomes rows", ["`1.5 cup rice` is cut into amount, unit and name.", "The 2 in `split` allows names with two words, such as green chilli.", "Old recipes are not filled a second time."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register `Recipe` with an ingredient inline in `notebook/admin.py`.", "Create the folders `notebook/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 10 recipes, 66 ingredient rows`", "Every recipe page in the admin shows its ingredients", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("`not enough values to unpack`", "Write every ingredient as amount, unit, name: `1 piece onion`.")],
    task=["Register Recipe in the admin with an inline for ingredients.", "Create a superuser and log in.", "Write a seed_demo command that adds sample recipes.", "Add one recipe from your home in the admin panel."],
    done=["You can edit a recipe and its ingredients on one page", "Running seed_demo twice does not create duplicates"],
    extra="Add the number of ingredients as a column in the admin list.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create give back?", "The row, and True or False for whether it is new."),
          ("What is an inline?", "Linked rows shown inside the page of the main row.")])
