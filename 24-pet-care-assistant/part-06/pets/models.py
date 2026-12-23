from django.db import models
from django.utils import timezone


class Species(models.TextChoices):
    DOG = "dog", "Dog"
    CAT = "cat", "Cat"
    BIRD = "bird", "Bird"
    RABBIT = "rabbit", "Rabbit"
    FISH = "fish", "Fish"


class Pet(models.Model):
    name = models.CharField(max_length=40)
    species = models.CharField("kind of pet", max_length=10, choices=Species.choices)
    breed = models.CharField(max_length=60, blank=True, help_text="This is optional")
    birth_date = models.DateField(help_text="A guess is fine")
    weight = models.DecimalField("weight (kg)", max_digits=5, decimal_places=2)
    notes = models.TextField(blank=True, help_text="Food, habits, things to remember")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def age(self):
        """For example: 5 months, 1 year, 7 years."""
        today = timezone.localdate()
        born = self.birth_date
        months = (today.year - born.year) * 12 + today.month - born.month
        if today.day < born.day:
            months -= 1  # this month is not complete yet
        number, word = (months // 12, "year") if months >= 12 else (months, "month")
        return f"{number} {word}" if number == 1 else f"{number} {word}s"
