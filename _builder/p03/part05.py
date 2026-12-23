def code(o):
    o.write("interview/models.py", '''
from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Question(models.Model):
    LEVELS = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]

    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    level = models.CharField(max_length=10, choices=LEVELS, default="easy")
    text = models.CharField("question", max_length=250)
    key_points = models.TextField(
        help_text="Points a good answer has, separated by commas. "
                  "Use / for another name. Example: primary key/pk, unique",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.text
''')
    o.run("manage.py", "makemigrations", "interview")

LESSON = dict(
    title="Models and migrations",
    goal="Create database tables for job roles and interview questions using Python classes.",
    outcomes=["Write a Django model", "Link two tables with a ForeignKey", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link to another table. Many questions belong to one role."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("interview/models.py", "class Role", 5, "The Role table", ["`unique=True` stops two roles with the same name.", "`ordering` sorts the roles by name."]),
          ("interview/models.py", "class Question", 11, "The Question table", ["`choices` allows only the three levels.", "`key_points` holds what a good answer should say.", "The slash lets us accept another name, such as pk."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `interview/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Role.objects.create(name=\"Python Developer\")`.", "Type `Role.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying interview.0001_initial... OK`", "The shell shows `<QuerySet [<Role: Python Developer>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: interview_role`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `interview` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A role with that name already exists.")],
    task=["Create a Role model with a unique name.", "Create a Question model with role, level, text, key points and created date.", "Make and apply the migrations.", "Add three roles using the Django shell."],
    done=["The migration file exists", "Role.objects.count() returns 3"],
    extra="In the shell, add one question to a role and print question.role.name.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What does a ForeignKey do?", "It links a row to one row of another table.")])
