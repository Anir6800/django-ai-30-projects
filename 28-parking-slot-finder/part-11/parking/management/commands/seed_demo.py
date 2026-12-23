"""Adds sample parking areas. The names and prices are made up. Safe to run many times."""
from django.core.management.base import BaseCommand

from parking.models import ParkingArea, Slot

# name, address, latitude, longitude, price per hour, car slots, bike slots
AREAS = [
    ("City Mall Parking", "Navrangpura", 23.0365, 72.5611, 30, 6, 6),
    ("Riverside Parking", "Ellis Bridge", 23.0180, 72.5700, 20, 8, 8),
    ("Old Market Parking", "Kalupur", 23.0290, 72.5985, 25, 4, 10),
    ("Station Parking", "Railway Station East", 23.0225, 72.6090, 20, 10, 10),
    ("University Gate Parking", "University Area", 23.0390, 72.5450, 10, 6, 12),
    ("Lake Garden Parking", "Vastrapur", 23.0395, 72.5290, 15, 6, 6),
    ("Tech Park Parking", "SG Highway", 23.0300, 72.5080, 25, 8, 4),
    ("South Bus Stand Parking", "Maninagar", 22.9962, 72.5996, 10, 6, 10),
]


class Command(BaseCommand):
    help = "Add sample parking areas"

    def handle(self, *args, **options):
        for name, address, lat, lng, price, cars, bikes in AREAS:
            area, _ = ParkingArea.objects.get_or_create(name=name, owner=None, defaults={
                "address": address, "lat": lat, "lng": lng, "price_per_hour": price,
                "car_slots": cars, "bike_slots": bikes,
            })
            area.make_slots()
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {ParkingArea.objects.count()} parking areas with {Slot.objects.count()} slots"
        ))
