def code(o):
    o.write("speaking/models.py", '''
from django.db import models


class Language(models.Model):
    name = models.CharField(max_length=60, unique=True)
    code = models.CharField(
        max_length=10, default="en-IN",
        help_text="The browser uses this code. Example: en-IN, hi-IN, fr-FR",
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Phrase(models.Model):
    LEVELS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]

    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    level = models.CharField(max_length=10, choices=LEVELS, default="easy")
    text = models.CharField("phrase", max_length=200)
    meaning = models.CharField(max_length=200, help_text="The meaning in simple English")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.text
''')
    o.run("manage.py", "makemigrations", "speaking")

LESSON = dict(
    title="Models and migrations",
    goal="Create database tables for languages and phrases using Python classes.",
    outcomes=["Write a Django model", "Link two tables with a ForeignKey", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link to another table. Many phrases belong to one language."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("speaking/models.py", "class Language", 6, "The Language table", ["`unique=True` stops two languages with the same name.", "`code` tells the browser which language to speak and hear."]),
          ("speaking/models.py", "class Phrase", 8, "The Phrase table", ["`choices` allows only the three levels.", "`ForeignKey` links each phrase to one language.", "`auto_now_add` saves the time automatically."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `speaking/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Language.objects.create(name=\"French\")`.", "Type `Language.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying speaking.0001_initial... OK`", "The shell shows `<QuerySet [<Language: French>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: speaking_language`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `speaking` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A language with that name already exists.")],
    task=["Create a Language model with a unique name and a code.", "Create a Phrase model with language, level, text, meaning and created date.", "Make and apply the migrations.", "Add three languages using the Django shell."],
    done=["The migration file exists", "Language.objects.count() returns 3"],
    extra="In the shell, change the code of French to fr-FR and save it.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("Why do we save a language code?", "The browser needs it to speak and hear the right language.")])
