"""Adds sample skills. Safe to run many times."""
from django.core.management.base import BaseCommand

from exchange.models import Skill

SKILLS = [
    ("Spoken English", "language", "Speak in simple sentences about your day, college and plans.", "Introduce yourself in five sentences"),
    ("Hindi", "language", "Read signs and hold a short friendly talk.", "Greetings and numbers from 1 to 20"),
    ("French Basics", "language", "Greet people and order food in French.", "Ten useful words and how to say them"),
    ("Sign Language Basics", "language", "Use simple signs to greet and introduce yourself.", "The signs for the letters of your name"),
    ("Guitar", "art", "Play simple songs with a few chords.", "How to hold the guitar and two easy chords"),
    ("Pencil Sketching", "art", "Draw faces and objects with light and shadow.", "Draw a cup with three shades"),
    ("Photography", "art", "Take clear phone photos with good light.", "Ten photos of one object near a window"),
    ("Kathak Basics", "art", "Learn basic steps, hand positions and rhythm.", "Standing position and the first rhythm"),
    ("Python Programming", "tech", "Write small programs with loops and functions.", "Install Python and write a number game"),
    ("Excel", "tech", "Use formulas, filters and charts for college data.", "Make a marks sheet with SUM and AVERAGE"),
    ("Web Page Design", "tech", "Build a simple page with HTML and CSS.", "Make a page about your favourite place"),
    ("Cooking Dal and Rice", "life", "Cook a complete simple meal on one stove.", "Wash, measure and boil rice correctly"),
    ("Stitching Repairs", "life", "Fix buttons, hems and small holes yourself.", "Sew on one button in two ways"),
    ("Bicycle Repair", "life", "Fix a flat tyre and adjust the brakes.", "Remove the wheel and find the hole"),
    ("Chess", "sport", "Know the rules, simple openings and checkmates.", "How each piece moves, then a small game"),
    ("Badminton", "sport", "Serve, move and keep a rally going.", "Grip, footwork and ten easy serves"),
]


class Command(BaseCommand):
    help = "Add sample skills"

    def handle(self, *args, **options):
        for name, category, description, first_session in SKILLS:
            Skill.objects.update_or_create(name=name, defaults={
                "category": category, "description": description,
                "first_session": first_session,
                "is_approved": True,
            })
        self.stdout.write(self.style.SUCCESS(f"Ready: {len(SKILLS)} skills"))
