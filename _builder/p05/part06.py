from text import K


def code(o):
    o = K.ops(o)
    o.write("recipes/admin.py", '''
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
''')
    o.write("recipes/management/__init__.py", "")
    o.write("recipes/management/commands/__init__.py", "")
    o.write("recipes/management/commands/seed_data.py", '''
"""Sample ingredients and recipes. Recipes are simple home versions written for this project."""

# One ingredient per line: name | category | diet | allergens | other names
INGREDIENTS = """
rice | grain | vegan | | basmati, cooked rice, chawal
poha | grain | vegan | | flattened rice
rava | grain | vegan | gluten | suji, semolina
wheat flour | grain | vegan | gluten | atta
maida | grain | vegan | gluten | all purpose flour
bread | grain | vegan | gluten | bread slices, pav
pasta | grain | vegan | gluten | macaroni, penne
noodles | grain | vegan | gluten | hakka noodles
oats | grain | vegan | gluten | rolled oats
besan | grain | vegan | | gram flour, chickpea flour
moong dal | protein | vegan | | moong, yellow dal
toor dal | protein | vegan | | arhar dal, tur dal
chickpeas | protein | vegan | | chana, chole, kabuli chana
rajma | protein | vegan | | kidney beans
tofu | protein | vegan | soy | bean curd
soy chunks | protein | vegan | soy | meal maker
paneer | protein | veg | dairy | cottage cheese
egg | protein | egg | egg | eggs, anda
chicken | protein | nonveg | | chicken breast
fish | protein | nonveg | fish | rohu, pomfret
prawns | protein | nonveg | shellfish | shrimp
onion | vegetable | vegan | | pyaz
tomato | vegetable | vegan | | tamatar
potato | vegetable | vegan | | aloo
capsicum | vegetable | vegan | | bell pepper, shimla mirch
carrot | vegetable | vegan | | gajar
peas | vegetable | vegan | | green peas, matar
spinach | vegetable | vegan | | palak
cauliflower | vegetable | vegan | | gobi
cabbage | vegetable | vegan | | patta gobi
beans | vegetable | vegan | | french beans, green beans
cucumber | vegetable | vegan | | kheera
mushroom | vegetable | vegan | |
corn | vegetable | vegan | | sweet corn, makai
ginger | spice | vegan | | adrak
garlic | spice | vegan | | lahsun
green chilli | spice | vegan | | chilli, mirchi, green chillies, chillies
coriander | spice | vegan | | dhania, coriander leaves
curry leaves | spice | vegan | | kadi patta
cumin | spice | vegan | | jeera
mustard seeds | spice | vegan | mustard | rai, mustard
turmeric | spice | vegan | | haldi
garam masala | spice | vegan | |
soy sauce | spice | vegan | soy, gluten |
salt | staple | vegan | | namak
water | staple | vegan | |
oil | staple | vegan | | cooking oil, sunflower oil
sugar | staple | vegan | | cheeni
lemon | fruit | vegan | | nimbu, lemon juice
banana | fruit | vegan | | kela
mango | fruit | vegan | | aam
coconut | fruit | vegan | | grated coconut, nariyal
milk | dairy | veg | dairy | doodh
yogurt | dairy | veg | dairy | curd, dahi
butter | dairy | veg | dairy | makhan
ghee | dairy | veg | dairy |
cheese | dairy | veg | dairy | cheese slice
honey | other | veg | | shahad
peanuts | nuts | vegan | peanut | groundnut, moongphali
cashews | nuts | vegan | tree nuts | kaju
"""

# title, diet, minutes, servings, ingredients, steps
RECIPES = [
    ("Vegetable Pulao", "vegan", 30, 3,
     "rice - 1 cup; onion - 1; carrot - 1; peas - half cup; ginger - 1 small piece; cumin - 1 tsp; oil - 2 tbsp; salt; water - 2 cups",
     "Wash the rice and keep it aside.; Heat oil and add cumin, onion and ginger.; Add the carrot and peas and cook for 3 minutes.; Add rice, water and salt. Cover and cook until the rice is soft."),
    ("Dal Tadka", "vegan", 35, 3,
     "toor dal - 1 cup; onion - 1; tomato - 1; garlic - 4 pieces; cumin - 1 tsp; turmeric - half tsp; oil - 1 tbsp; salt; water - 3 cups",
     "Pressure cook the dal with turmeric and water until soft.; Heat oil and add cumin and garlic.; Add onion and tomato and cook until soft.; Mix with the dal, add salt and boil for 5 minutes."),
    ("Kanda Poha", "vegan", 20, 2,
     "poha - 2 cups; onion - 1; peanuts - 2 tbsp; mustard seeds - 1 tsp; green chilli - 1; curry leaves - 6; turmeric - half tsp; lemon - half; oil - 1 tbsp; salt",
     "Wash the poha and let the water drain.; Fry the peanuts in oil and keep them aside.; Add mustard seeds, curry leaves, chilli and onion.; Add turmeric, salt and poha. Mix gently for 3 minutes.; Add peanuts and lemon juice."),
    ("Paneer Bhurji", "veg", 20, 2,
     "paneer - 200 g; onion - 1; tomato - 1; capsicum - half; green chilli - 1; turmeric - half tsp; oil - 1 tbsp; salt",
     "Crumble the paneer with your hands.; Cook onion, chilli and capsicum in oil.; Add tomato, turmeric and salt and cook until soft.; Add the paneer and mix for 3 minutes."),
    ("Masala Omelette", "egg", 10, 1,
     "egg - 2; onion - half; tomato - half; green chilli - 1; coriander - 1 tbsp; oil - 1 tsp; salt",
     "Beat the eggs with salt.; Add chopped onion, tomato, chilli and coriander.; Pour into a hot oiled pan.; Cook both sides until the egg is fully set."),
    ("Home Style Chicken Curry", "nonveg", 45, 4,
     "chicken - 500 g; onion - 2; tomato - 2; ginger - 1 piece; garlic - 6 pieces; garam masala - 1 tsp; turmeric - half tsp; oil - 3 tbsp; salt; water - 1 cup",
     "Cook the onion in oil until brown.; Add ginger, garlic and tomato and cook until soft.; Add chicken, turmeric and salt and mix for 5 minutes.; Add water, cover and cook until the chicken is fully done with no pink inside.; Add garam masala."),
    ("Lemon Rice", "vegan", 15, 2,
     "rice - 2 cups cooked; lemon - 1; peanuts - 2 tbsp; mustard seeds - 1 tsp; curry leaves - 8; turmeric - half tsp; oil - 1 tbsp; salt",
     "Heat oil and fry the peanuts.; Add mustard seeds, curry leaves and turmeric.; Add the cooked rice and salt and mix.; Turn off the heat and add lemon juice."),
    ("Curd Rice", "veg", 10, 2,
     "rice - 2 cups cooked; yogurt - 1 cup; ginger - 1 small piece; mustard seeds - 1 tsp; curry leaves - 6; oil - 1 tsp; salt",
     "Mix the cooled rice, yogurt, ginger and salt.; Heat oil and add mustard seeds and curry leaves.; Pour it over the rice and mix."),
    ("Rava Upma", "vegan", 20, 2,
     "rava - 1 cup; onion - 1; carrot - half; mustard seeds - 1 tsp; curry leaves - 6; green chilli - 1; oil - 2 tbsp; salt; water - 2 cups",
     "Roast the rava on low heat and keep it aside.; Heat oil and add mustard seeds, curry leaves, chilli, onion and carrot.; Add water and salt and let it boil.; Add rava slowly while mixing. Cover for 3 minutes."),
    ("Chana Masala", "vegan", 40, 3,
     "chickpeas - 2 cups boiled; onion - 2; tomato - 2; ginger - 1 piece; garlic - 4 pieces; cumin - 1 tsp; garam masala - 1 tsp; oil - 2 tbsp; salt; water - 1 cup",
     "Cook cumin and onion in oil until brown.; Add ginger, garlic and tomato and cook until soft.; Add chickpeas, garam masala, salt and water.; Cook for 15 minutes and mash a few chickpeas to make it thick."),
    ("Palak Paneer", "veg", 35, 3,
     "spinach - 1 bunch; paneer - 200 g; onion - 1; garlic - 4 pieces; green chilli - 1; garam masala - half tsp; oil - 2 tbsp; salt; water",
     "Boil the spinach for 2 minutes, cool it and grind it.; Cook onion, garlic and chilli in oil.; Add the spinach and salt and cook for 5 minutes.; Add paneer cubes and garam masala."),
    ("Veg Hakka Noodles", "vegan", 25, 2,
     "noodles - 1 packet; cabbage - 1 cup; carrot - 1; capsicum - 1; garlic - 4 pieces; soy sauce - 1 tbsp; oil - 2 tbsp; salt; water",
     "Boil the noodles, drain them and add a little oil.; Cook garlic and vegetables on high heat for 3 minutes.; Add noodles, soy sauce and salt and mix well."),
    ("Besan Chilla", "vegan", 20, 2,
     "besan - 1 cup; onion - 1; tomato - 1; green chilli - 1; coriander - 1 tbsp; turmeric - a pinch; oil - 1 tbsp; salt; water - three quarter cup",
     "Mix besan, turmeric, salt and water without lumps.; Add the chopped vegetables.; Spread on a hot oiled pan.; Cook both sides until golden."),
    ("Mango Lassi", "veg", 5, 2,
     "mango - 1; yogurt - 1 cup; milk - half cup; sugar - 1 tbsp",
     "Cut the mango into pieces.; Blend everything until smooth.; Serve cold."),
]
''')
    o.write("recipes/management/commands/seed_demo.py", '''
"""Adds sample ingredients and recipes. Safe to run many times."""
from django.core.management.base import BaseCommand

from recipes.models import Ingredient, Recipe

from .seed_data import INGREDIENTS, RECIPES


def one_per_line(text):
    return "\\n".join(part.strip() for part in text.split(";"))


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
            Recipe.objects.get_or_create(title=title, defaults={
                "diet": diet, "minutes": minutes, "servings": servings,
                "ingredients": one_per_line(ingredients), "steps": one_per_line(steps),
            })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Ingredient.objects.count()} ingredients, {Recipe.objects.count()} recipes"
        ))
''')


LESSON = K.lesson(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the store room of a restaurant. Guests never see it, but the staff go there to add, change and count the food.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("recipes/admin.py", "@admin.register(Ingredient)", 5, "Show ingredients in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("recipes/management/commands/seed_demo.py", "def handle", 7, "Add the sample data", ["`handle` runs when you call the command.", "One text line becomes one ingredient.", "`get_or_create` avoids duplicate rows."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `recipes/admin.py`.", "Create the folders `recipes/management/commands/`, each with an empty `__init__.py`.", "Copy `seed_data.py` with the sample ingredients and recipes.", "Write `seed_demo.py` and run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 60 ingredients, 14 recipes`", "Ingredients and Recipes are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("`not enough values to unpack`", "Each ingredient line needs four `|` signs, even when a part is empty.")],
    task=["Register Ingredient and Recipe in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds the sample data.", "Add one more ingredient from the admin panel."],
    done=["You can search ingredients in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add one recipe from your own home to the sample data.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("What does list_display control?", "The columns shown in the admin list.")])
