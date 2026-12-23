"""Adds sample crops and diseases. Safe to run many times."""
from django.core.management.base import BaseCommand

from plantcare.models import Crop, Disease

CROPS = {"Tomato": "Tamatar", "Potato": "Aloo", "Rice": "Dhan", "Wheat": "Gehun",
         "Cotton": "Kapas", "Chilli": "Mirch", "Mango": "Aam"}

# crop, disease, main sign, how it looks, safe first steps
DISEASES = [
    ("Tomato", "Early blight", "brown", "Brown spots with rings, first on the older, lower leaves.",
     "Remove the affected leaves. Water the soil, not the leaves. Do not grow tomato in the same place every year."),
    ("Tomato", "Yellow leaf curl", "yellow", "Small leaves that turn yellow and curl up. The plant stops growing well.",
     "It is spread by whiteflies. Use yellow sticky traps and remove badly affected plants."),
    ("Tomato", "Powdery mildew", "white", "White, powder-like patches on the leaves.",
     "Give the plants more space and air. Remove the leaves with many patches."),
    ("Potato", "Late blight", "brown", "Dark, wet-looking patches that grow fast in cool and wet weather.",
     "Act quickly and ask an expert the same day. Do not leave affected plants in the field."),
    ("Potato", "Early blight", "brown", "Dry brown spots with rings on older leaves.",
     "Remove affected leaves and use healthy seed potatoes next time."),
    ("Rice", "Brown spot", "brown", "Many small, oval brown spots on the leaves.",
     "Check the soil health. This disease is worse when the plants lack nutrients."),
    ("Rice", "Bacterial leaf blight", "yellow", "Yellow stripes that start at the leaf tip and edges and later dry up.",
     "Drain extra water from the field and do not use too much nitrogen fertiliser."),
    ("Wheat", "Stripe rust", "yellow", "Lines of yellow powder along the leaf, mostly in cool weather.",
     "It spreads with the wind. Tell the local agriculture office early and choose resistant seeds."),
    ("Wheat", "Powdery mildew", "white", "White or grey powder on the leaves and stem.",
     "Do not plant too close together, so air can move between the plants."),
    ("Cotton", "Fusarium wilt", "yellow", "Leaves turn yellow from the edge and the plant droops.",
     "The disease lives in the soil. Change the crop next season and choose resistant seeds."),
    ("Cotton", "Alternaria leaf spot", "brown", "Round brown spots with thin rings.",
     "Remove old plant parts after harvest and keep the plants well fed."),
    ("Chilli", "Powdery mildew", "white", "White powder, mostly on the lower side of the leaf. Leaves may fall.",
     "Give more space between plants and remove fallen leaves."),
    ("Chilli", "Cercospora leaf spot", "brown", "Round spots with a light centre and a dark brown edge.",
     "Remove affected leaves and do not wet the leaves in the evening."),
    ("Mango", "Powdery mildew", "white", "White powder on flowers and young leaves.",
     "Cut crowded branches so that sunlight and air can enter."),
    ("Mango", "Anthracnose", "brown", "Dark brown spots on leaves, flowers and fruit, mostly in wet weather.",
     "Collect fallen leaves and fruit, and cut dead branches."),
]


class Command(BaseCommand):
    help = "Add sample crops and diseases"

    def handle(self, *args, **options):
        for name, local_name in CROPS.items():
            Crop.objects.get_or_create(name=name, defaults={"local_name": local_name})
        for crop, name, main_sign, signs, care in DISEASES:
            Disease.objects.get_or_create(
                crop=Crop.objects.get(name=crop), name=name, owner=None,
                defaults={"main_sign": main_sign, "signs": signs, "care": care},
            )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Crop.objects.count()} crops, {Disease.objects.count()} diseases"
        ))
