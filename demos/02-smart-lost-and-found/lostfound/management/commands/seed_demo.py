"""Adds sample places and items. Safe to run many times."""
from datetime import timedelta

from django.conf import settings
from django.core.files.base import File
from django.core.management.base import BaseCommand
from django.utils import timezone

from lostfound.models import Item, Place
from lostfound.services.photos import fingerprint, make_copy, open_photo

PLACES = {
    "Academic block": ["Library", "Computer lab", "Exam hall"],
    "Student centre": ["Canteen", "Auditorium"],
    "Outdoor area": ["Parking", "Sports ground", "Main gate"],
}

# kind, title, category, colour, place, days ago, description
ITEMS = [
    ("lost", "Black laptop bag", "bag", "black", "Computer lab", 5,
     "Black bag with two zips. It has a charger and a maths notebook inside."),
    ("lost", "Keys with a red tag", "keys", "grey", "Parking", 2,
     "Three silver keys on one ring with a small red plastic tag."),
    ("lost", "Brown leather wallet", "wallet", "brown", "Canteen", 6,
     "Old brown wallet with a button. There is a bus pass inside."),
    ("lost", "Green cricket cap", "clothing", "green", "Sports ground", 4,
     "Dark green cap with a white line on the front."),
    ("found", "Blue bottle with a star sticker", "bottle", "blue", "Canteen", 1,
     "Blue steel water bottle with a yellow star sticker. It was left on a table."),
    ("found", "Black backpack", "bag", "black", "Computer lab", 4,
     "Black bag with zips and a laptop charger inside. Found under a desk."),
    ("found", "Bunch of keys", "keys", "grey", "Main gate", 1,
     "Silver keys on a ring with a red tag. Found near the gate."),
    ("found", "Red umbrella", "other", "red", "Main gate", 3,
     "Folding red umbrella with a black handle."),
    ("found", "Grey calculator", "electronics", "grey", "Exam hall", 5,
     "Scientific calculator with a scratch on the back cover."),
    ("found", "White earphones", "electronics", "white", "Library", 2,
     "White wired earphones found in the reading room."),
]

PHOTOS = {
    "Blue bottle with a star sticker": "found_bottle.jpg",
    "Black backpack": "black_backpack.jpg",
    "Bunch of keys": "keys.jpg",
}


def add_photo(item, file_name):
    with open(settings.BASE_DIR / "samples" / file_name, "rb") as file:
        photo = open_photo(File(file))
    item.photo_hash = fingerprint(photo)
    item.photo.save("photo.jpg", make_copy(photo))


class Command(BaseCommand):
    help = "Add sample places and items"

    def handle(self, *args, **options):
        for area, names in PLACES.items():
            for name in names:
                Place.objects.get_or_create(name=name, defaults={"area": area})
        today = timezone.localdate()
        for kind, title, category, colour, place, days, text in ITEMS:
            item, _ = Item.objects.get_or_create(kind=kind, title=title, owner=None, defaults={
                "category": category, "colour": colour, "description": text,
                "place": Place.objects.get(name=place), "date": today - timedelta(days=days),
            })
            if title in PHOTOS and not item.photo:
                add_photo(item, PHOTOS[title])
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Place.objects.count()} places, {Item.objects.count()} items"
        ))
