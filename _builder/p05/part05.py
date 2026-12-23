from text import K


def code(o):
    o = K.ops(o)
    o.write("recipes/models.py", '''
from django.db import models

DIETS = [
    ("vegan", "Vegan"),
    ("veg", "Vegetarian"),
    ("egg", "Vegetarian with egg"),
    ("nonveg", "Non-vegetarian"),
]


class Ingredient(models.Model):
    name = models.CharField(max_length=60, unique=True)
    aliases = models.CharField(
        max_length=200, blank=True,
        help_text="Other names, separated by commas. Example: curd, dahi",
    )
    category = models.CharField(max_length=30, blank=True)
    diet = models.CharField(max_length=10, choices=DIETS, default="vegan")
    allergens = models.CharField(
        max_length=100, blank=True, help_text="Example: gluten, soy",
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Recipe(models.Model):
    title = models.CharField(max_length=120)
    diet = models.CharField(max_length=10, choices=DIETS, default="veg")
    minutes = models.PositiveSmallIntegerField(default=30)
    servings = models.PositiveSmallIntegerField(default=2)
    ingredients = models.TextField(help_text="One per line. Example: rice - 1 cup")
    steps = models.TextField(help_text="One step per line")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title", "id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", "recipes")


LESSON = K.lesson(
    title="Models and migrations",
    goal="Create database tables for ingredients and recipes using Python classes.",
    outcomes=["Write a Django model", "Choose the right field types", "Create and apply migrations"],
    analogy="A model is like the labels on kitchen boxes. The labels decide what goes where: name, diet, allergy. Each saved ingredient is one new box on the shelf.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Field", "One column, such as short text, long text or a number."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("recipes/models.py", "class Ingredient", 11, "The Ingredient table", ["`unique=True` stops two rows with the same name.", "`aliases` keeps other names, so dahi and yogurt are the same food.", "`allergens` is used later to hide unsafe recipes."]),
          ("recipes/models.py", "class Recipe", 8, "The Recipe table", ["`choices` allows only the four diets in our list.", "`TextField` keeps many lines: one ingredient on each line.", "`auto_now_add` saves the time automatically."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write the `DIETS` list and both classes in `recipes/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Ingredient.objects.create(name=\"rice\")`.", "Type `Ingredient.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying recipes.0001_initial... OK`", "The shell shows `<QuerySet [<Ingredient: rice>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: recipes_recipe`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `recipes` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "An ingredient with that name already exists.")],
    task=["Create an Ingredient model with name, aliases, category, diet and allergens.", "Create a Recipe model with title, diet, minutes, servings, ingredients and steps.", "Make and apply the migrations.", "Add three ingredients using the Django shell."],
    done=["The migration file exists", "Ingredient.objects.count() returns 3"],
    extra="In the shell, find all ingredients whose name starts with p using name__startswith.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What does choices do in a field?", "It allows only values from a fixed list.")])
