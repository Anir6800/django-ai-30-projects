def code(o):
    o.write("news/models.py", '''
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Article(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    source_name = models.CharField(max_length=80, help_text="Who published the story")
    text = models.TextField(max_length=20000, help_text="Up to 20,000 letters")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", "news")

LESSON = dict(
    title="Models and migrations",
    goal="Create database tables for categories and news articles using Python classes.",
    outcomes=["Write a Django model", "Link two tables with a ForeignKey", "Create and apply migrations"],
    analogy="A model is like the heading row of an Excel sheet. It decides which columns exist. Each saved object is one new row.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link to another table. Many articles belong to one category."),
              ("Migration", "A saved list of database changes that Django can apply.")],
    code=[("news/models.py", "class Category", 6, "The Category table", ["`unique=True` stops two categories with the same name.", "`verbose_name_plural` stops the admin from writing Categorys."]),
          ("news/models.py", "class Article", 9, "The Article table", ["`source_name` keeps who published the story.", "`auto_now_add` saves the time automatically.", "The minus sign sorts newest first."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `news/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Category.objects.create(name=\"Science\")`.", "Type `Category.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying news.0001_initial... OK`", "The shell shows `<QuerySet [<Category: Science>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: news_category`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `news` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A category with that name already exists.")],
    task=["Create a Category model with a unique name.", "Create an Article model with category, title, source, text and created date.", "Make and apply the migrations.", "Add three categories using the Django shell."],
    done=["The migration file exists", "Category.objects.count() returns 3"],
    extra="In the shell, add one article to a category and print article.category.name.",
    quiz=[("What does one model class become?", "One database table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database."),
          ("What does a ForeignKey do?", "It links a row to one row of another table.")])
