from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from .services.schedule import group_name


class Species(models.TextChoices):
    DOG = "dog", "Dog"
    CAT = "cat", "Cat"
    BIRD = "bird", "Bird"
    RABBIT = "rabbit", "Rabbit"
    FISH = "fish", "Fish"


class PetQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample pets (no owner) plus the user's own pets."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class Pet(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="pets",
        help_text="Empty means a sample pet that everyone can see",
    )
    name = models.CharField(max_length=40)
    species = models.CharField("kind of pet", max_length=10, choices=Species.choices)
    breed = models.CharField(max_length=60, blank=True, help_text="This is optional")
    birth_date = models.DateField(help_text="A guess is fine")
    weight = models.DecimalField("weight (kg)", max_digits=5, decimal_places=2)
    notes = models.TextField(blank=True, help_text="Food, habits, things to remember")

    objects = PetQuerySet.as_manager()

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


class Kind(models.TextChoices):
    FOOD = "food", "Food"
    VACCINE = "vaccine", "Vaccine"
    BATH = "bath", "Bath"
    WALK = "walk", "Walk or play"
    CLEANING = "cleaning", "Cleaning"
    VET = "vet", "Vet visit"


class Repeat(models.TextChoices):
    NONE = "none", "Only once"
    DAILY = "daily", "Every day"
    WEEKLY = "weekly", "Every week"
    MONTHLY = "monthly", "Every month"
    YEARLY = "yearly", "Every year"


class Reminder(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="reminders")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    title = models.CharField(max_length=80, help_text="Example: Rabies vaccine")
    due_at = models.DateTimeField("date and time")
    repeat = models.CharField(max_length=10, choices=Repeat.choices, default=Repeat.NONE)
    start_at = models.DateTimeField(null=True, editable=False)  # the first date never changes
    done = models.BooleanField(default=False)
    mail_sent_for = models.DateTimeField(null=True, editable=False)  # the due time of the last mail

    class Meta:
        ordering = ["due_at", "id"]

    def __str__(self):
        return f"{self.title} for {self.pet}"

    def save(self, *args, **kwargs):
        self.start_at = self.start_at or self.due_at
        super().save(*args, **kwargs)

    @property
    def group(self):
        return "Done" if self.done else group_name(self.due_at, timezone.now())


class CareLog(models.Model):
    """One finished piece of work. It stays even when the reminder is deleted."""
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name="logs")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    title = models.CharField(max_length=80)
    done_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-done_at", "-id"]

    def __str__(self):
        return f"{self.title} for {self.pet}"
