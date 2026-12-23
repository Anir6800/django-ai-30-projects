from text import K


def code(o):
    o = K.ops(o)
    o.write("notebook/models.py", '''
from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

MEALS = [
    ("breakfast", "Breakfast"), ("lunch", "Lunch"), ("snack", "Snack"), ("dinner", "Dinner"),
]
UNITS = [
    ("g", "g"), ("kg", "kg"), ("ml", "ml"), ("l", "litre"),
    ("tsp", "teaspoon"), ("tbsp", "tablespoon"), ("cup", "cup"), ("piece", "piece"),
]


class Recipe(models.Model):
    title = models.CharField(max_length=120)
    meal = models.CharField(max_length=10, choices=MEALS, default="lunch")
    servings = models.PositiveSmallIntegerField(
        default=2, help_text="For how many people?"
    )
    minutes = models.PositiveSmallIntegerField(default=30)
    steps = models.TextField(help_text="One step per line")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title", "id"]

    def __str__(self):
        return self.title


class Ingredient(models.Model):
    recipe = models.ForeignKey(
        Recipe, on_delete=models.CASCADE, related_name="ingredients"
    )
    name = models.CharField(max_length=60)
    amount = models.DecimalField(
        max_digits=7, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    unit = models.CharField(max_length=10, choices=UNITS, default="g")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.name}: {self.amount.normalize():f} {self.get_unit_display()}"
''')
    o.run("manage.py", "makemigrations", "notebook")


LESSON = K.lesson(
    title="Models and migrations",
    goal="Create one table for recipes and one table for their ingredients, and connect them.",
    outcomes=["Write a Django model", "Connect two tables with a ForeignKey", "Create and apply migrations"],
    analogy="A recipe page in a notebook has one title but many ingredient lines. We do the same: one row in the Recipe table and many rows in the Ingredient table that point to it.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link to a row in another table. Many ingredients point to one recipe."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("notebook/models.py", "class Recipe", 8, "The Recipe table", ["`choices` allows only the four meals in our list.", "`servings` is important later, when we change the number of people."]),
          ("notebook/models.py", "class Ingredient", 9, "The Ingredient table", ["`CASCADE` removes the ingredients when the recipe is deleted.", "`DecimalField` keeps 0.5 exactly. A normal float can be slightly wrong.", "The amount must be more than zero."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write the `MEALS` and `UNITS` lists in `notebook/models.py`.", "Write the `Recipe` and `Ingredient` classes.", "Run `python manage.py makemigrations`, then `python manage.py migrate`.", "Open `python manage.py shell` and type `Recipe.objects.create(title=\"Dal Rice\")`.", "Type `Recipe.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying notebook.0001_initial... OK`", "The shell shows `<QuerySet [<Recipe: Dal Rice>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: notebook_recipe`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `notebook` is in `INSTALLED_APPS` and the file is saved."),
              ("`NOT NULL constraint failed`", "An ingredient needs a recipe. Create the recipe first.")],
    task=["Create a Recipe model with title, meal, servings, minutes and steps.", "Create an Ingredient model with recipe, name, amount and unit.", "Make and apply the migrations.", "Add one recipe with two ingredients in the Django shell."],
    done=["The migration file exists", "recipe.ingredients.count() returns 2"],
    extra="Add a unit for a packet and make a new migration.",
    quiz=[("Why do we use two tables and not one?", "One recipe can have any number of ingredients."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What does CASCADE do here?", "It deletes the ingredients when their recipe is deleted.")])
