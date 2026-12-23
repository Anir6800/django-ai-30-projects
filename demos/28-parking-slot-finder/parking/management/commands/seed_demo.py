"""Adds sample parking areas. The names and prices are made up. Safe to run many times."""
import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from parking.models import Booking, HourRecord, ParkingArea, Slot
from parking.services.availability import book, make_start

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


def add_sample_bookings():
    """Made-up bookings for today and the next 3 days, so some slots are taken."""
    Booking.objects.filter(user=None).delete()
    rng = random.Random(28)  # the same "random" bookings every time
    today = timezone.localdate()

    def sample(area, vehicle, day, hour, hours):
        start = make_start(today + timedelta(days=day), hour)
        number = f"GJ01XX{rng.randint(1, 9999):04d}"
        book(None, area, vehicle, start, start + timedelta(hours=hours), number)

    for area in ParkingArea.objects.filter(owner=None):
        for day in range(4):
            for _ in range(area.car_slots + 2):
                vehicle = rng.choice(["car", "car", "bike"])
                sample(area, vehicle, day, rng.randint(6, 21), rng.randint(1, 4))
    # The old market is always full for cars from 8:00 to 20:00.
    market = ParkingArea.objects.get(name="Old Market Parking", owner=None)
    for day in range(4):
        for hour in range(8, 20):
            for _ in range(market.car_slots):
                sample(market, "car", day, hour, 1)


# For each area: busiest hour and top percent on weekdays, then the same for weekends.
PATTERNS = {
    "City Mall Parking": (18, 80, 17, 98), "Riverside Parking": (18, 60, 18, 95),
    "Old Market Parking": (13, 95, 13, 80), "Station Parking": (9, 95, 11, 70),
    "University Gate Parking": (11, 90, 11, 35), "Lake Garden Parking": (19, 65, 18, 95),
    "Tech Park Parking": (12, 95, 12, 30), "South Bus Stand Parking": (10, 85, 12, 70),
}


def add_past_hours():
    """Made-up past data: 28 days, from 6:00 to 22:00. Real life has surprises, so we add noise."""
    rng = random.Random(28)
    today = timezone.localdate()
    records = []
    for area in ParkingArea.objects.filter(owner=None):
        week_hour, week_top, end_hour, end_top = PATTERNS[area.name]
        for days_ago in range(28, 0, -1):
            date = today - timedelta(days=days_ago)
            peak, top = (end_hour, end_top) if date.weekday() >= 5 else (week_hour, week_top)
            for hour in range(6, 23):
                percent = top - 8 * abs(hour - peak) + rng.randint(-12, 12)
                records.append(HourRecord(area=area, date=date, hour=hour,
                                          percent=min(100, max(2, percent))))
    HourRecord.objects.filter(area__owner=None).delete()
    HourRecord.objects.bulk_create(records)


class Command(BaseCommand):
    help = "Add sample parking areas"

    def handle(self, *args, **options):
        for name, address, lat, lng, price, cars, bikes in AREAS:
            area, _ = ParkingArea.objects.get_or_create(name=name, owner=None, defaults={
                "address": address, "lat": lat, "lng": lng, "price_per_hour": price,
                "car_slots": cars, "bike_slots": bikes,
            })
            area.make_slots()
        add_sample_bookings()
        add_past_hours()
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {ParkingArea.objects.count()} parking areas with {Slot.objects.count()} slots"
        ))
