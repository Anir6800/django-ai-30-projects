from datetime import time

from django.db import models


class Interest(models.TextChoices):
    HISTORY = "history", "History"
    NATURE = "nature", "Nature and views"
    FOOD = "food", "Food"
    SHOPPING = "shopping", "Shopping"
    MUSEUM = "museum", "Art and museums"
    FAITH = "faith", "Religious places"


class Place(models.Model):
    name = models.CharField(max_length=80)
    city = models.CharField(max_length=60)
    interest = models.CharField(
        max_length=20, choices=Interest.choices, default=Interest.HISTORY)
    lat = models.FloatField("latitude", help_text="Example: 23.0225")
    lng = models.FloatField("longitude", help_text="Example: 72.5714")
    ticket = models.PositiveIntegerField("ticket price (Rs)", default=0)
    visit_minutes = models.PositiveIntegerField("visit time (minutes)", default=60)
    opens = models.TimeField(default=time(9, 0), help_text="Example: 09:00")
    closes = models.TimeField(default=time(18, 0), help_text="Example: 18:00")
    about = models.TextField(blank=True)

    class Meta:
        ordering = ["city", "name"]

    def __str__(self):
        return f"{self.name}, {self.city}"
