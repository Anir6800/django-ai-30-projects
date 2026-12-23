"""Adds made-up sample pets. Safe to run many times."""
from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from pets.models import Pet, Reminder

# name, species, breed, age in days, weight, notes
PETS = [
    ("Bruno", "dog", "Labrador", 1150, "27.50", "Loves long walks. Eats two times a day."),
    ("Kitty", "cat", "Indian cat", 760, "3.80", "Sleeps on the balcony. Afraid of loud sounds."),
    ("Mithu", "bird", "Budgerigar", 500, "0.04", "Likes sunflower seeds, but only a few."),
    ("Snowy", "rabbit", "White rabbit", 300, "1.90", "Eats fresh hay all day."),
    ("Goldie", "fish", "Goldfish", 200, "0.03", "Lives in a 60 litre tank."),
    ("Simba", "dog", "Indian dog", 140, "8.20", "A young dog. Vaccines are not complete yet."),
]

# pet, kind, title, days from today, hour, repeat
REMINDERS = [
    ("Bruno", "food", "Evening meal", 0, 19, "daily"),
    ("Bruno", "vaccine", "Rabies vaccine", 25, 11, "yearly"),
    ("Kitty", "cleaning", "Change the litter", 1, 8, "daily"),
    ("Mithu", "cleaning", "Clean the cage", 3, 10, "weekly"),
    ("Snowy", "food", "Buy fresh hay", 5, 17, "weekly"),
    ("Goldie", "cleaning", "Change part of the water", 2, 9, "weekly"),
    ("Simba", "vaccine", "Next puppy vaccine", 9, 11, "none"),
    ("Simba", "bath", "Bath with dog shampoo", 14, 12, "monthly"),
]


def add_reminders(today):
    """New dates every time, so the sample data never looks old."""
    Reminder.objects.filter(pet__owner=None).delete()
    for name, kind, title, days, hour, repeat in REMINDERS:
        due_at = datetime.combine(today + timedelta(days=days), time(hour))
        Reminder.objects.create(
            pet=Pet.objects.get(name=name, owner=None), kind=kind, title=title,
            due_at=timezone.make_aware(due_at), repeat=repeat)


class Command(BaseCommand):
    help = "Add sample pets"

    def handle(self, *args, **options):
        today = timezone.localdate()
        for name, species, breed, days, weight, notes in PETS:
            Pet.objects.get_or_create(name=name, species=species, owner=None, defaults={
                "breed": breed, "birth_date": today - timedelta(days=days),
                "weight": weight, "notes": notes,
            })
        add_reminders(today)
        kinds = Pet.objects.order_by().values("species").distinct().count()
        self.stdout.write(self.style.SUCCESS(f"Ready: {Pet.objects.count()} pets of {kinds} kinds"))
