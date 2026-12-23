"""Adds sample reviews. Safe to run many times. All products and reviews are invented."""
from django.core.management.base import BaseCommand

from reviews.models import Review

# (product, rating, text)
REVIEWS = [
    ("ZenBeat Earbuds", 4, "Sound is clear and the battery lasts about five hours. "
     "The case feels a little cheap, but it closes well."),
    ("ZenBeat Earbuds", 5, "BEST EARBUDS EVER!!! Buy now, buy now! 100% guaranteed amazing sound. "
     "Everyone must buy this!"),
    ("AquaPure Bottle", 5, "Amazing product. Amazing quality. Amazing price. Amazing seller. Must buy!"),
    ("AquaPure Bottle", 3, "Keeps water cold till evening. The lid started leaking after two weeks, "
     "so I keep it straight in my bag."),
    ("LumaDesk Lamp", 5, "Excellent lamp, very happy with this product, fast delivery and best quality, "
     "highly recommended to all."),
    ("LumaDesk Lamp", 5, "Excellent lamp, very happy with the product, fast delivery and best quality, "
     "highly recommended for all."),
    ("LumaDesk Lamp", 4, "Three brightness levels are useful for night study. "
     "The wire is short, so I had to buy an extension."),
    ("SnugFit Backpack", 5, "Worst zip. It broke in one week and the seller refused a refund. Very poor."),
    ("SnugFit Backpack", 4, "Fits a 15 inch laptop and two notebooks. Straps are soft. "
     "The side pocket is too small for my bottle."),
    ("SnugFit Backpack", 1, "Very bad. Do not buy."),
]


class Command(BaseCommand):
    help = "Add sample reviews"

    def handle(self, *args, **options):
        for product, rating, text in REVIEWS:
            Review.objects.get_or_create(
                product=product, rating=rating, text=text, owner=None)
        self.stdout.write(self.style.SUCCESS(f"Ready: {Review.objects.count()} reviews"))
