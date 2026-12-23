from common import lesson

def code(o):
    o.write("captions/admin.py", '''
from django.contrib import admin

from .models import Post, Topic


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ["name", "hashtags"]
    search_fields = ["name", "hashtags"]


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ["title", "topic", "mood", "created_at"]
    list_filter = ["mood", "topic"]
    search_fields = ["title", "caption", "hashtags"]
''')
    o.write("captions/management/__init__.py", "")
    o.write("captions/management/commands/__init__.py", "")
    o.write("captions/management/commands/seed_demo.py", '''
"""Adds sample topics and posts. Safe to run many times."""
from django.core.management.base import BaseCommand

from captions.models import Post, Topic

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


class Command(BaseCommand):
    help = "Add sample topics and posts"

    def handle(self, *args, **options):
        for name, hashtags in TOPICS.items():
            Topic.objects.get_or_create(name=name, defaults={"hashtags": hashtags})
        for title, topic_name, mood, caption in POSTS:
            topic = Topic.objects.get(name=topic_name)
            Post.objects.get_or_create(title=title, defaults={
                "topic": topic, "mood": mood, "caption": caption, "hashtags": topic.hashtags,
            })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Topic.objects.count()} topics, {Post.objects.count()} posts"
        ))
''')

LESSON = lesson(
    title="Admin panel and sample data",
    goal="Manage your data in Django's admin panel and fill the database with one command.",
    outcomes=["Create an admin user", "Register models in the admin", "Write a custom management command"],
    analogy="The admin panel is the staff room of your website. Visitors never see it, but staff can add, change and remove data there.",
    concepts=[("Admin site", "A ready website from Django for managing your tables."),
              ("Superuser", "A user who can do everything in the admin."),
              ("Management command", "Your own `python manage.py something` command.")],
    code=[("captions/admin.py", "@admin.register(Post)", 5, "Show posts in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("captions/management/commands/seed_demo.py", "def handle", 8, "Add the sample data", ["`handle` runs when you call the command.", "`get_or_create` avoids duplicate rows.", "Topics come first, because each post needs a topic."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `captions/admin.py`.", "Create the folders `captions/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 8 topics, 7 posts`", "Topics and Posts are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Topic and Post in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds topics and posts.", "Add one more topic from the admin panel."],
    done=["You can filter posts by mood in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add a topic for your own hobby with four hashtags.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("Why must the topics be added first?", "Each post has a ForeignKey to a topic.")])
