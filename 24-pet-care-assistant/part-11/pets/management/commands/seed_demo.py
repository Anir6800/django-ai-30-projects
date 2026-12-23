"""Adds made-up sample pets. Safe to run many times."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from pets.models import Pet

# name, species, breed, age in days, weight, notes
PETS = [
    ("Bruno", "dog", "Labrador", 1150, "27.50", "Loves long walks. Eats two times a day."),
    ("Kitty", "cat", "Indian cat", 760, "3.80", "Sleeps on the balcony. Afraid of loud sounds."),
    ("Mithu", "bird", "Budgerigar", 500, "0.04", "Likes sunflower seeds, but only a few."),
    ("Snowy", "rabbit", "White rabbit", 300, "1.90", "Eats fresh hay all day."),
    ("Goldie", "fish", "Goldfish", 200, "0.03", "Lives in a 60 litre tank."),
    ("Simba", "dog", "Indian dog", 140, "8.20", "A young dog. Vaccines are not complete yet."),
]


class Command(BaseCommand):
    help = "Add sample pets"

    def handle(self, *args, **options):
        today = timezone.localdate()
        for name, species, breed, days, weight, notes in PETS:
            Pet.objects.get_or_create(name=name, species=species, owner=None, defaults={
                "breed": breed, "birth_date": today - timedelta(days=days),
                "weight": weight, "notes": notes,
            })
        kinds = Pet.objects.order_by().values("species").distinct().count()
        self.stdout.write(self.style.SUCCESS(f"Ready: {Pet.objects.count()} pets of {kinds} kinds"))
