from django.conf import settings
from django.db import models
from django.db.models import Q

KINDS = [
    ("top", "Top"), ("bottom", "Bottom"), ("onepiece", "One-piece"),
    ("outer", "Jacket or sweater"), ("shoes", "Shoes"), ("accessory", "Accessory"),
]
COLOURS = [
    ("black", "Black"), ("white", "White"), ("grey", "Grey"), ("brown", "Brown"),
    ("cream", "Cream"), ("blue", "Blue"), ("green", "Green"), ("red", "Red"),
    ("pink", "Pink"), ("yellow", "Yellow"),
]
OCCASIONS = [
    ("college", "College"), ("office", "Office"), ("party", "Party"),
    ("festival", "Festival"), ("sport", "Sport"), ("home", "Home"),
]
WARMTH = [(1, "1 - Very light"), (2, "2 - Light"), (3, "3 - Medium"), (4, "4 - Warm"), (5, "5 - Very warm")]


class ClothingItemQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample items (no owner) plus the user's own items."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class ClothingItem(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="items",
        help_text="Empty means a sample item that everyone can see",
    )
    name = models.CharField(max_length=80)
    kind = models.CharField("Type", max_length=10, choices=KINDS, default="top")
    colour = models.CharField(max_length=10, choices=COLOURS, default="blue")
    warmth = models.PositiveSmallIntegerField(choices=WARMTH, default=1)
    rain_safe = models.BooleanField(default=False, help_text="Rain does not harm it")
    occasions = models.CharField(
        max_length=80, blank=True, help_text="Separated by commas: college, home",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ClothingItemQuerySet.as_manager()

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return self.name

    def occasion_list(self):
        return [name.strip() for name in self.occasions.split(",") if name.strip()]


class City(models.Model):
    name = models.CharField(max_length=60, unique=True)
    state = models.CharField(max_length=60)
    latitude = models.FloatField()
    longitude = models.FloatField()
    sample_temperature = models.SmallIntegerField(help_text="Invented value for demo mode")
    sample_rain = models.PositiveSmallIntegerField(help_text="Invented chance of rain, 0 to 100")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "cities"

    def __str__(self):
        return self.name


class Plan(models.Model):
    """One saved result: the weather of that moment and the best outfits."""
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="plans"
    )
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="plans")
    occasion = models.CharField(max_length=10, choices=OCCASIONS)
    only_mine = models.BooleanField(default=False)
    weather = models.JSONField(default=dict)
    outfits = models.JSONField(default=list)
    tip = models.TextField(blank=True)
    tip_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.get_occasion_display()} in {self.city}"
