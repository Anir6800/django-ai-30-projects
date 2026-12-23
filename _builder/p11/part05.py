from common import lesson

def code(o):
    o.write("captions/models.py", '''
from django.db import models


class Topic(models.Model):
    name = models.CharField(max_length=40, unique=True)
    hashtags = models.CharField(max_length=200, help_text="Example: #travel #trip")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


MOODS = [("happy", "Happy"), ("calm", "Calm"), ("funny", "Funny"), ("proud", "Proud")]


class Post(models.Model):
    title = models.CharField(max_length=80, help_text="Example: Sunset on the hill")
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT)
    mood = models.CharField(max_length=10, choices=MOODS)
    caption = models.TextField(blank=True, max_length=300)
    hashtags = models.CharField(blank=True, max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", "captions")

LESSON = lesson(
    title="Models and migrations",
    goal="Create database tables for topics and posts using Python classes.",
    outcomes=["Write a Django model", "Link two tables with a ForeignKey", "Create and apply migrations"],
    analogy="Think of a photo album. The labels such as Travel or Food are the topics. Each photo page is a post, and every page has one label.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link between tables. One topic can have many posts."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("captions/models.py", "class Topic", 3, "The Topic table", ["`unique=True` stops two topics with the same name.", "`hashtags` keeps ready tags for each topic."]),
          ("captions/models.py", "class Post", 7, "The Post table", ["`mood` allows only the four values in `MOODS`.", "`caption` may be empty, because the app will suggest one later.", "`PROTECT` stops us from deleting a topic that is in use."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `captions/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Topic.objects.create(name=\"Travel\", hashtags=\"#travel #trip\")`.", "Type `Topic.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying captions.0001_initial... OK`", "The shell shows `<QuerySet [<Topic: Travel>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: captions_topic`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `captions` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A topic with that name already exists.")],
    task=["Create a Topic model with name and hashtags.", "Create a Post model with title, topic, mood, caption and hashtags.", "Make and apply the migrations.", "Add three topics using the Django shell."],
    done=["The migration file exists", "Topic.objects.count() returns 3"],
    extra="In the shell, create one Post and read its topic name with post.topic.name.",
    quiz=[("What does one model class become?", "One database table."),
          ("What does a ForeignKey do?", "It links a row to a row in another table."),
          ("What does blank=True mean?", "The field may stay empty in a form.")])
