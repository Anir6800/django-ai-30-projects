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
