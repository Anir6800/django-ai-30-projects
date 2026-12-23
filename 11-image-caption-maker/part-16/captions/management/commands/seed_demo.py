"""Adds sample topics and posts. Safe to run many times."""
from django.conf import settings
from django.core.files.base import File
from django.core.management.base import BaseCommand

from captions.models import Post, Topic
from captions.services.photos import make_copy, open_photo

TOPICS = {
    "College life": "#collegelife #campus #students #classmates",
    "Festival": "#festival #celebration #lights #family",
    "Food": "#food #foodie #homemade #tasty",
    "Friends": "#friends #together #goodtimes #memories",
    "Nature": "#nature #outdoors #naturelovers #greenery",
    "Pets": "#pets #petlove #animals #cute",
    "Sports": "#sports #fitness #teamwork #matchday",
    "Travel": "#travel #trip #weekend #explore",
}

# title, topic, mood, caption
POSTS = [
    ("Team photo after the match", "Sports", "proud", "We ran, we fell, we got up and we won together."),
    ("My dog in a paper hat", "Pets", "funny", "He did not ask for this hat, but he is the king now."),
    ("Diwali lights at home", "Festival", "happy", "Small lamps, big smiles and too many sweets."),
    ("Last day of college", "College life", "proud", "We came for a degree and we leave with a family."),
    ("Evening on the beach", "Travel", "calm", "The waves have no exams and no alarms."),
    ("Lunch made by me", "Food", "proud", "My first biryani. The kitchen survived too."),
    ("Sunset on the hill", "Nature", "calm", "The sky changed its colours and nobody was in a hurry."),
]

PHOTOS = {
    "Sunset on the hill": "sunset.jpg",
    "Lunch made by me": "food.jpg",
    "Evening on the beach": "beach.jpg",
}


class Command(BaseCommand):
    help = "Add sample topics and posts"

    def handle(self, *args, **options):
        for name, hashtags in TOPICS.items():
            Topic.objects.get_or_create(name=name, defaults={"hashtags": hashtags})
        for title, topic_name, mood, caption in POSTS:
            topic = Topic.objects.get(name=topic_name)
            post, _ = Post.objects.get_or_create(title=title, owner=None, defaults={
                "topic": topic, "mood": mood, "caption": caption, "hashtags": topic.hashtags,
            })
            if title in PHOTOS and not post.photo:
                with open(settings.BASE_DIR / "samples" / PHOTOS[title], "rb") as file:
                    post.photo.save("photo.jpg", make_copy(open_photo(File(file))))
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Topic.objects.count()} topics, {Post.objects.count()} posts"
        ))
