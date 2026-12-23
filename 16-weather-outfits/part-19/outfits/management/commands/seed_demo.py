"""Adds a sample wardrobe. Safe to run many times."""
from django.core.management.base import BaseCommand

from outfits.models import City, ClothingItem

# name | type | colour | warmth | rain-safe | occasions
ITEMS = """
White Cotton T-shirt | top | white | 1 | no | college, sport, home
Blue Office Shirt | top | blue | 2 | no | office, college
Cream Linen Kurta | top | cream | 1 | no | festival, college, home
Red Check Shirt | top | red | 2 | no | college, party
Black Party Top | top | black | 2 | no | party
Grey Sports Jersey | top | grey | 1 | no | sport
Grey Thermal Top | top | grey | 3 | no | college, office, home
Blue Jeans | bottom | blue | 2 | no | college, party, home
Black Office Trousers | bottom | black | 2 | no | office, party
Cream Linen Trousers | bottom | cream | 1 | no | office, college, festival, home
Black Track Pants | bottom | black | 1 | yes | sport, home
Brown Wool Trousers | bottom | brown | 3 | no | office, college
Green Silk Saree | onepiece | green | 3 | no | festival, party
Yellow Cotton Salwar Suit | onepiece | yellow | 2 | no | college, office, festival, home
Blue Raincoat | outer | blue | 1 | yes | college, office, sport
Blue Denim Jacket | outer | blue | 2 | no | college, party
Grey Wool Sweater | outer | grey | 3 | no | college, office, festival, home
Black Winter Coat | outer | black | 5 | yes | college, office, party
White Sports Shoes | shoes | white | 2 | no | sport, college
Black Leather Shoes | shoes | black | 2 | no | office, party
Brown Sandals | shoes | brown | 1 | no | festival, college, home
Black Rain Boots | shoes | black | 2 | yes | college, office, home
Black Umbrella | accessory | black | 1 | yes | college, office, party, festival, home
Red Wool Scarf | accessory | red | 4 | no | college, office, party, festival, home
White Cap | accessory | white | 1 | no | sport, college, home
"""


# city | state | latitude | longitude | sample temperature | sample rain chance
CITIES = """
Bengaluru | Karnataka | 12.97 | 77.59 | 22 | 30
Chennai | Tamil Nadu | 13.08 | 80.27 | 34 | 10
Delhi | Delhi | 28.61 | 77.21 | 14 | 0
Guwahati | Assam | 26.14 | 91.74 | 24 | 70
Jaipur | Rajasthan | 26.91 | 75.79 | 38 | 0
Kolkata | West Bengal | 22.57 | 88.36 | 29 | 60
Mumbai | Maharashtra | 19.08 | 72.88 | 27 | 80
Shimla | Himachal Pradesh | 31.10 | 77.17 | 4 | 40
"""


class Command(BaseCommand):
    help = "Add a sample wardrobe"

    def handle(self, *args, **options):
        for line in ITEMS.strip().splitlines():
            name, kind, colour, warmth, rain, occasions = [x.strip() for x in line.split("|")]
            ClothingItem.objects.get_or_create(name=name, owner=None, defaults={
                "kind": kind, "colour": colour, "warmth": warmth,
                "rain_safe": rain == "yes", "occasions": occasions,
            })
        kinds = ClothingItem.objects.values("kind").order_by("kind").distinct().count()
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {ClothingItem.objects.count()} items, {kinds} types"
        ))
        for line in CITIES.strip().splitlines():
            name, state, latitude, longitude, temperature, rain = [x.strip() for x in line.split("|")]
            City.objects.get_or_create(name=name, defaults={
                "state": state, "latitude": latitude, "longitude": longitude,
                "sample_temperature": temperature, "sample_rain": rain,
            })
