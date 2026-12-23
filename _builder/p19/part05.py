def code(o):
    o.write("docs/models.py", '''
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Document(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    text = models.TextField(help_text="All the words of the document")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", "docs")

LESSON = dict(
    title="Models and migrations",
    goal="Create database tables for categories and documents using Python classes.",
    outcomes=["Write a Django model", "Link two tables with a ForeignKey", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link to another table. Many documents belong to one category."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("docs/models.py", "class Category", 6, "The Category table", ["`unique=True` stops two categories with the same name.", "`verbose_name_plural` stops the admin from writing Categorys."]),
          ("docs/models.py", "class Document", 8, "The Document table", ["`TextField` has no small length limit.", "`auto_now_add` saves the time automatically.", "The minus sign sorts newest first."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `docs/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Category.objects.create(name=\"Reports\")`.", "Type `Category.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying docs.0001_initial... OK`", "The shell shows `<QuerySet [<Category: Reports>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: docs_category`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `docs` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A category with that name already exists.")],
    task=["Create a Category model with a unique name.", "Create a Document model with category, title, text and created date.", "Make and apply the migrations.", "Add three categories using the Django shell."],
    done=["The migration file exists", "Category.objects.count() returns 3"],
    extra="In the shell, add one document to a category and print document.category.name.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What does a ForeignKey do?", "It links a row to one row of another table.")])
