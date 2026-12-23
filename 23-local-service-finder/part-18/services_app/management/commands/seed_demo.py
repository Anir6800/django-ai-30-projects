"""Adds sample areas and providers. All names and numbers are made up. Safe to run many times."""
from django.core.management.base import BaseCommand

from services_app.models import Area, Provider, Review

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

# category -> name, area, price per hour, years of experience, about
PROVIDERS = {
    "tutor": [
        ("Easy Maths Classes", "Navrangpura", 300, 6, "Maths and science for class 8 to 12, at home or online."),
        ("Python with Neha", "Satellite", 500, 4, "Python basics and project help for college students."),
        ("Little Stars Tuition", "Maninagar", 250, 9, "All subjects for class 1 to 7."),
        ("Clear English Coaching", "Chandkheda", 350, 5, "Spoken English and interview practice."),
    ],
    "electrician": [
        ("Bright Spark Electric", "Navrangpura", 250, 12, "Fans, lights, switches and full house wiring."),
        ("Safe Wire Services", "Vastrapur", 300, 8, "Fuse problems, new points and safety checks."),
        ("Volt Care", "Maninagar", 200, 3, "Small electric repairs on the same day."),
        ("City Power Works", "Naroda", 350, 15, "Shop and office wiring, inverters and meters."),
    ],
    "plumber": [
        ("Quick Tap Repairs", "Satellite", 250, 7, "Leaking taps, blocked sinks and new fittings."),
        ("Blue Pipe Plumbing", "Navrangpura", 300, 11, "Bathroom fitting, water tanks and pipelines."),
        ("Home Flow Plumber", "Naroda", 220, 4, "Fast help for small leaks."),
        ("Clean Drain Team", "Bopal", 400, 10, "Drain cleaning with machines."),
    ],
    "designer": [
        ("Pixel Mango Studio", "Vastrapur", 600, 5, "Logos, posters and social media designs."),
        ("Neat Card Design", "Satellite", 400, 3, "Visiting cards, invitations and banners."),
        ("Home Look Interiors", "Bopal", 800, 9, "Simple interior ideas for small homes."),
        ("Print and Paint", "Maninagar", 350, 6, "Shop boards and T-shirt prints."),
    ],
    "mobile": [
        ("Screen Fix Point", "Navrangpura", 300, 6, "Screens, batteries and charging ports."),
        ("Phone Doctor Desk", "Maninagar", 250, 5, "Water damage and speaker problems."),
        ("Smart Mobile Care", "Chandkheda", 280, 4, "Software problems and data backup."),
        ("Sector Phone Repairs", "Sector 21", 320, 8, "All common phone repairs."),
    ],
    "computer": [
        ("Fast Byte Repairs", "Vastrapur", 400, 10, "Slow laptops, SSD upgrades and virus removal."),
        ("Laptop Help Hub", "Navrangpura", 450, 7, "Keyboard, screen and battery changes."),
        ("Desk PC Service", "Naroda", 300, 12, "Desktop repair and printer setup."),
        ("Net and PC Friend", "Sector 21", 350, 5, "Wi-Fi setup and Windows installation."),
    ],
}

# One group of stars for each provider. An empty group means no reviews yet.
STARS = [[5, 5, 4, 5], [5], [4, 4, 5], [3, 4], [5, 4, 5, 5, 4], [4, 4], [3, 2, 4], [4, 5, 4],
         [4, 5], [5, 5, 5, 4], [], [4, 3, 4], [5, 5, 4], [4], [5, 4, 4], [3, 3],
         [4, 4, 5, 4], [2, 3, 3], [5, 4], [4, 4], [5, 5, 5, 5, 4], [4, 5, 4], [3, 4, 4], []]
COMMENTS = {
    5: "Excellent work and on time.", 4: "Good work, fair price.",
    3: "Work was fine but came late.", 2: "The problem came back after a week.",
}


class Command(BaseCommand):
    help = "Add sample areas and providers"

    def handle(self, *args, **options):
        for name, city, lat, lng in AREAS:
            Area.objects.get_or_create(name=name, city=city, defaults={"lat": lat, "lng": lng})
        number = 0
        for category, rows in PROVIDERS.items():
            for name, area, rate, years, about in rows:
                number += 1
                provider, created = Provider.objects.get_or_create(name=name, category=category, owner=None, defaults={
                    "area": Area.objects.get(name=area), "rate": rate, "experience": years,
                    "about": about, "phone": f"00000{number:05d}",
                })
                if created or not provider.reviews.filter(is_sample=True).exists():
                    for stars in STARS[number - 1]:
                        Review.objects.create(provider=provider, stars=stars,
                                              comment=COMMENTS[stars], is_sample=True)
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Provider.objects.count()} providers in {Area.objects.count()} areas"
        ))
