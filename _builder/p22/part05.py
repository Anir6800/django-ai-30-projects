from common import lesson

def code(o):
    o.write("market/models.py", '''
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=40, unique=True, help_text="Example: Books")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


CONDITIONS = [("new", "Like new"), ("good", "Good"), ("used", "Used a lot")]


class Product(models.Model):
    title = models.CharField(max_length=80, help_text="Example: Gear bicycle, 26 inch")
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    condition = models.CharField(max_length=5, choices=CONDITIONS)
    age_years = models.PositiveSmallIntegerField(
        "Age in years", validators=[MaxValueValidator(30)],
        help_text="0 means less than one year",
    )
    original_price = models.PositiveIntegerField(
        "Price when new", validators=[MinValueValidator(1)], help_text="In rupees",
    )
    price = models.PositiveIntegerField(
        "Your price", validators=[MinValueValidator(1)], help_text="In rupees",
    )
    area = models.CharField(max_length=60, help_text="Example: Andheri East. Not your full address")
    description = models.TextField(blank=True, max_length=1000)
    contact = models.CharField(
        max_length=80, blank=True,
        help_text="Phone or email. Only a buyer whose offer is accepted can see it.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title
''')
    o.run("manage.py", "makemigrations", "market")

LESSON = lesson(
    title="Models and migrations",
    goal="Create database tables for categories and products using Python classes.",
    outcomes=["Write a Django model", "Link two tables with a ForeignKey", "Create and apply migrations"],
    analogy="Think of a second-hand shop. Each shelf has a name, such as Books, and each item on it has a small price tag. The shelf is the Category table and the tag is the Product table.",
    concepts=[("Model", "A Python class that becomes one database table."),
              ("ForeignKey", "A link between tables. One category can have many products."),
              ("Validator", "A small rule for one field, such as: the price must be at least 1.")],
    code=[("market/models.py", "class Category", 2, "The Category table", ["`unique=True` stops two categories with the same name."]),
          ("market/models.py", "class Product", 9, "The Product table", ["`category` links each product to one category.", "`condition` uses a fixed list of three values.", "The age and the price when new help us find a fair price on Day 13."]),
          ("market/models.py", "    contact = ", 4, "Think about privacy early", ["No page shows the contact yet.", "On Day 15 only the right buyer will see it."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py shell"],
    build=["Write both classes in `market/models.py`.", "Run `python manage.py makemigrations`.", "Run `python manage.py migrate`.", "Open `python manage.py shell` and type `Category.objects.create(name=\"Books\")`.", "Type `Category.objects.all()` to see it."],
    expected=["`makemigrations` creates `0001_initial.py`", "`migrate` prints `Applying market.0001_initial... OK`", "The shell shows `<QuerySet [<Category: Books>]>`", "The website itself looks the same today"],
    mistakes=[("`no such table: market_category`", "You forgot `python manage.py migrate`."),
              ("`No changes detected`", "Check that `market` is in `INSTALLED_APPS` and the file is saved."),
              ("`UNIQUE constraint failed`", "A category with that name already exists.")],
    task=["Create a Category model with a name.", "Create a Product model with condition, age, two prices, area and contact.", "Make and apply the migrations.", "Add three categories using the Django shell."],
    done=["The migration file exists", "Category.objects.count() returns 3"],
    extra="In the shell, add one product to a category and read it back with category.products.all().",
    quiz=[("What does one model class become?", "One database table."),
          ("What does a ForeignKey do?", "It links a row to a row in another table."),
          ("Difference between makemigrations and migrate?", "The first writes the change file; the second applies it to the database.")])
