from django.conf import settings
from django.db import models
from django.db.models import Q

DIETS = [
    ("vegan", "Vegan"),
    ("veg", "Vegetarian"),
    ("egg", "Vegetarian with egg"),
    ("nonveg", "Non-vegetarian"),
]

ALLERGIES = [
    ("gluten", "Gluten (wheat)"), ("dairy", "Milk and dairy"), ("egg", "Egg"),
    ("peanut", "Peanut"), ("tree nuts", "Tree nuts"), ("soy", "Soy"),
    ("fish", "Fish"), ("shellfish", "Shellfish"), ("mustard", "Mustard"),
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
    diet = models.CharField(max_length=10, choices=DIETS, default="veg")
    minutes = models.PositiveSmallIntegerField(default=30)
    servings = models.PositiveSmallIntegerField(default=2)
    ingredients = models.TextField(help_text="One per line. Example: rice - 1 cup")
    steps = models.TextField(help_text="One step per line")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = RecipeQuerySet.as_manager()

    class Meta:
        ordering = ["title", "id"]

    def __str__(self):
        return self.title

    def ingredient_lines(self):
        return [line.strip() for line in self.ingredients.splitlines() if line.strip()]

    def step_lines(self):
        return [line.strip() for line in self.steps.splitlines() if line.strip()]


class FoodProfile(models.Model):
    """One user's diet, allergies and food that is always at home."""
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="food_profile"
    )
    diet = models.CharField(max_length=10, choices=DIETS, default="nonveg")
    allergies = models.JSONField(default=list, blank=True)
    staples = models.CharField(
        max_length=300, blank=True, default="salt, water, oil",
        help_text="Food you always have. It is not counted in the match score.",
    )

    def __str__(self):
        return f"Food profile of {self.owner}"


class FoodSearch(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="searches"
    )
    ingredients = models.TextField(max_length=1000)
    max_minutes = models.PositiveSmallIntegerField(null=True, blank=True)
    diet = models.CharField(max_length=10, choices=DIETS)
    allergies = models.JSONField(default=list)
    best_score = models.PositiveSmallIntegerField(default=0)
    results = models.JSONField(default=list)
    hidden = models.JSONField(default=dict)
    not_known = models.JSONField(default=list)
    idea = models.JSONField(default=dict)
    idea_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name_plural = "food searches"

    def __str__(self):
        return self.ingredients[:60]
