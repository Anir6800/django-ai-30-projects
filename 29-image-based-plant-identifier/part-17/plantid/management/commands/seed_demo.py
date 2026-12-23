"""Adds plant types and common Indian plants. Safe to run many times."""
from django.core.management.base import BaseCommand

from plantid.models import Plant, PlantType

FIELDS = ["local_name", "plant_type", "leaf_shape", "leaf_edge", "leaf_size",
          "leaf_smell", "leaf_colour", "care"]
PLANTS = {
    "Holy basil": ("Tulsi", "Herb", "oval", "toothed", "small", "yes", "dark",
                   "Needs sunlight for some hours every day. Water when the top soil is dry."),
    "Mint": ("Pudina", "Herb", "oval", "toothed", "small", "yes", "light",
             "Likes moist soil and some shade. It spreads fast, so grow it in a pot."),
    "Curry leaf": ("Kadi patta", "Shrub", "feather", "smooth", "small", "yes", "dark",
                   "Likes strong sun and warm weather. Do not give too much water."),
    "Neem": ("", "Tree", "feather", "toothed", "medium", "no", "dark",
             "Needs full sun and a lot of space. An old tree needs very little water."),
    "Mango": ("Aam", "Tree", "long", "smooth", "large", "no", "dark",
              "Needs full sun and deep soil. Water a young tree often."),
    "Banana": ("Kela", "Herb", "long", "smooth", "large", "no", "light",
               "Needs a lot of water, sun and good soil. The tall trunk is not wood."),
    "Papaya": ("Papita", "Herb", "hand", "toothed", "large", "no", "light",
               "Needs full sun. Water must not stand around the roots."),
    "Hibiscus": ("Gudhal", "Shrub", "oval", "toothed", "medium", "no", "dark",
                 "Needs sunlight for flowers. Water often in summer."),
    "Rose": ("Gulab", "Shrub", "feather", "toothed", "small", "no", "dark",
             "Needs sun in the morning. Cut old flowers so that new ones grow."),
    "Aloe vera": ("Ghritkumari", "Succulent", "long", "spiny", "large", "no", "light",
                  "Keep it in bright light. Water only when the soil is fully dry."),
    "Snake plant": ("", "Succulent", "long", "smooth", "large", "no", "other",
                    "Grows in low light too. Water rarely. Harmful to pets if eaten."),
    "Money plant": ("", "Climber", "heart", "smooth", "medium", "no", "light",
                    "Grows indoors in soil or water. Harmful to children and pets if eaten."),
    "Betel leaf": ("Paan", "Climber", "heart", "smooth", "medium", "yes", "dark",
                   "Likes shade, warm air and moist soil. Give it something to climb."),
    "Peepal": ("", "Tree", "heart", "smooth", "medium", "no", "dark",
               "A very large tree. Do not plant it near walls, because roots can break them."),
    "Banyan": ("Bargad", "Tree", "oval", "smooth", "large", "no", "dark",
               "Needs a very large open place. Its hanging roots become new trunks."),
}


class Command(BaseCommand):
    help = "Add plant types and sample plants"

    def handle(self, *args, **options):
        for name, values in PLANTS.items():
            details = dict(zip(FIELDS, values))
            kind, _ = PlantType.objects.get_or_create(name=details["plant_type"])
            details["plant_type"] = kind
            Plant.objects.get_or_create(
                name=name, owner=None, defaults=details)
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {PlantType.objects.count()} plant types, {Plant.objects.count()} plants"
        ))
