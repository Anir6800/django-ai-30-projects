from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.conf import settings
from django.db import models
from django.db.models import Q

MEALS = [
    ("breakfast", "Breakfast"), ("lunch", "Lunch"), ("snack", "Snack"), ("dinner", "Dinner"),
]
UNITS = [
    ("g", "g"), ("kg", "kg"), ("ml", "ml"), ("l", "litre"),
    ("tsp", "teaspoon"), ("tbsp", "tablespoon"), ("cup", "cup"), ("piece", "piece"),
]


class RecipeQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample recipes (no owner) plus the user's own recipes."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Recipe(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="recipes",
        help_text="Empty means a sample recipe that everyone can see",
    )
    title = models.CharField(max_length=120)
    meal = models.CharField(max_length=10, choices=MEALS, default="lunch")
    servings = models.PositiveSmallIntegerField(
        default=2, help_text="For how many people?"
    )
    minutes = models.PositiveSmallIntegerField(default=30)
    steps = models.TextField(help_text="One step per line")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = RecipeQuerySet.as_manager()

    class Meta:
        ordering = ["title", "id"]

    def __str__(self):
        return self.title

    def step_lines(self):
        return [line.strip() for line in self.steps.splitlines() if line.strip()]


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


class PlannedMeal(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="planned_meals"
    )
    date = models.DateField()
    meal = models.CharField(max_length=10, choices=MEALS, default="dinner")
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    servings = models.PositiveSmallIntegerField(
        default=4, help_text="How many people will eat?",
        validators=[MinValueValidator(1), MaxValueValidator(50)],
    )

    class Meta:
        ordering = ["date", "id"]

    def __str__(self):
        return f"{self.recipe} on {self.date:%d %b}"


class ShoppingList(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shopping_lists"
    )
    week = models.DateField()
    finished = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Shopping for the week of {self.week:%d %b %Y}"


class ShoppingItem(models.Model):
    shopping_list = models.ForeignKey(
        ShoppingList, on_delete=models.CASCADE, related_name="items"
    )
    name = models.CharField(max_length=60)
    amount = models.CharField(max_length=40)
    done = models.BooleanField(default=False)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.name}: {self.amount}"
