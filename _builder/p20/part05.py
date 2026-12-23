from common import *


def code(o):
    o.write(M, '''
from django.db import models

INTENTS = [
    ("complaint", "Complaint"),
    ("meeting", "Meeting"),
    ("leave", "Leave request"),
    ("question", "Question"),
    ("thanks", "Thank you note"),
    ("other", "Other"),
]


class EmailTemplate(models.Model):
    name = models.CharField(max_length=80)
    intent = models.CharField(
        "for this kind of email", max_length=12, choices=INTENTS, default="other")
    body = models.TextField("main text")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["intent", "name"]

    def __str__(self):
        return self.name
''')
    o.run("manage.py", "makemigrations", APP)


LESSON = dict(
    title="Models and migrations",
    goal="Create a database table that stores ready texts for email replies.",
    outcomes=["Write a Django model", "Use a fixed list of choices", "Create and apply migrations"],
    analogy="An email template is like a leave form in a school office. The polite words are already printed. You only fill in the empty places.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("Choices", "A fixed list of allowed values, such as Meeting or Complaint."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[(M, "INTENTS", 8, "Kinds of email", ["Each pair has a short code for the database and a text for people.", "`Intent` means what the writer of the email wants."]),
          (M, "class EmailTemplate", 6, "The fields of a template", ["`choices` allows only values from the list.", "`TextField` has no small length limit."]),
          (M, "class Meta", 5, "Order and name", ["Templates are sorted by kind and then by name.", "`__str__` gives each template a readable name."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write `INTENTS` and the `EmailTemplate` class in `mailhelper/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and create one with `EmailTemplate.objects.create(...)`.", "Type `EmailTemplate.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying mailhelper.0001_initial... OK`", "The shell shows `<EmailTemplate: Test>`", "The website itself looks the same today"],
    mistakes=[("`no such table: mailhelper_emailtemplate`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `mailhelper` is in `INSTALLED_APPS` and the file is saved."),
              ("An email template and an HTML template sound the same", "An HTML template makes a web page. Our email template is a row in the database.")],
    task=["Create an EmailTemplate model with name, intent, body and created date.", "Allow only the kinds of email in your list.", "Make and apply the migration.", "Add three email templates using the Django shell."],
    done=["The migration file exists", "EmailTemplate.objects.count() returns 3"],
    extra="In the shell, call get_intent_display() on one template and see what it returns.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("Why do we use choices for the intent?", "So nobody can save a kind of email that our code does not know.")])
code, LESSON = part(code, LESSON)
