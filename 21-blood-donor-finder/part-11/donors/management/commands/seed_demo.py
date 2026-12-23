"""Adds sample areas and donors. All people and phone numbers are made up. Safe to run many times."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from donors.models import Area, Donor

# The centre of each area (approximate).
AREAS = [
    ("Navrangpura", "Ahmedabad", 23.0365, 72.5611),
    ("Maninagar", "Ahmedabad", 22.9962, 72.5996),
    ("Satellite", "Ahmedabad", 23.0300, 72.5176),
    ("Bopal", "Ahmedabad", 23.0336, 72.4634),
    ("Vastrapur", "Ahmedabad", 23.0395, 72.5290),
    ("Naroda", "Ahmedabad", 23.0707, 72.6500),
    ("Chandkheda", "Ahmedabad", 23.1124, 72.5850),
    ("Sector 21", "Gandhinagar", 23.2330, 72.6500),
]

# name, blood group, area, days since the last donation (None = never), gap in days
DONORS = [
    ("Aarav Sample", "O+", "Navrangpura", 200, 90),
    ("Diya Sample", "O+", "Maninagar", None, 120),
    ("Kabir Demo", "O+", "Naroda", 30, 90),
    ("Meera Demo", "O+", "Bopal", 150, 120),
    ("Rohan Test", "O+", "Chandkheda", 95, 90),
    ("Sara Test", "O+", "Sector 21", None, 120),
    ("Vivaan Sample", "A+", "Satellite", 120, 90),
    ("Isha Sample", "A+", "Navrangpura", 60, 120),
    ("Arjun Demo", "A+", "Naroda", None, 90),
    ("Nisha Demo", "A+", "Vastrapur", 180, 120),
    ("Yash Test", "B+", "Maninagar", 300, 90),
    ("Pooja Test", "B+", "Navrangpura", None, 120),
    ("Dev Sample", "B+", "Satellite", 45, 90),
    ("Anaya Sample", "B+", "Chandkheda", 130, 120),
    ("Karan Demo", "B+", "Naroda", 100, 90),
    ("Riya Demo", "AB+", "Vastrapur", 210, 120),
    ("Neel Test", "AB+", "Maninagar", None, 90),
    ("Tara Test", "O-", "Navrangpura", 140, 120),
    ("Om Sample", "O-", "Bopal", 20, 90),
    ("Kiara Sample", "A-", "Maninagar", None, 120),
    ("Aditya Demo", "A-", "Sector 21", 400, 90),
    ("Zoya Demo", "B-", "Satellite", 125, 120),
    ("Manav Test", "B-", "Naroda", 91, 90),
    ("Leela Test", "AB-", "Vastrapur", None, 120),
]


class Command(BaseCommand):
    help = "Add sample areas and donors"

    def handle(self, *args, **options):
        for name, city, lat, lng in AREAS:
            Area.objects.get_or_create(name=name, city=city, defaults={"lat": lat, "lng": lng})
        today = timezone.localdate()
        for number, (name, group, area, days, gap) in enumerate(DONORS, start=1):
            last = today - timedelta(days=days) if days else None
            Donor.objects.get_or_create(name=name, phone=f"00000{number:05d}", defaults={
                "blood_group": group, "area": Area.objects.get(name=area),
                "last_donation": last, "gap_days": gap, "consent": True,
            })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Donor.objects.count()} donors in {Area.objects.count()} areas"
        ))
