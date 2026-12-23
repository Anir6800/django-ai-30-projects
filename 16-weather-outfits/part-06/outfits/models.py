from django.db import models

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


class ClothingItem(models.Model):
    name = models.CharField(max_length=80)
    kind = models.CharField("Type", max_length=10, choices=KINDS, default="top")
    colour = models.CharField(max_length=10, choices=COLOURS, default="blue")
    warmth = models.PositiveSmallIntegerField(choices=WARMTH, default=1)
    rain_safe = models.BooleanField(default=False, help_text="Rain does not harm it")
    occasions = models.CharField(
        max_length=80, blank=True, help_text="Separated by commas: college, home",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return self.name

    def occasion_list(self):
        return [name.strip() for name in self.occasions.split(",") if name.strip()]
