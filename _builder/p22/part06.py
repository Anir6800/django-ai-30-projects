from common import lesson

def code(o):
    o.write("market/admin.py", '''
from django.contrib import admin

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["title", "category", "condition", "price", "created_at"]
    list_filter = ["category", "condition"]
    search_fields = ["title", "description"]
''')
    o.write("market/management/__init__.py", "")
    o.write("market/management/commands/__init__.py", "")
    o.write("market/management/commands/seed_demo.py", '''
"""Adds sample products. All prices are invented. Safe to run many times."""
from django.core.management.base import BaseCommand

from market.models import Category, Product

# category: (title, condition, age in years, price when new, price now, area)
PRODUCTS = {
    "Phones": [
        ("Android phone, 128 GB", "good", 2, 16000, 7500, "Andheri East"),
        ("Phone with new battery", "good", 3, 14000, 5200, "Dadar"),
        ("Phone with box and bill", "new", 1, 20000, 13800, "Powai"),
        ("Old phone, small scratch", "used", 4, 12000, 2600, "Thane"),
    ],
    "Laptops": [
        ("Laptop for coding, 16 GB", "good", 2, 60000, 36000, "Vashi"),
        ("Light laptop, 8 GB", "good", 3, 45000, 21500, "Dadar"),
        ("Laptop with new SSD", "used", 5, 40000, 11000, "Kurla"),
        ("Student laptop, 1 year old", "new", 1, 38000, 28500, "Powai"),
    ],
    "Bicycles": [
        ("Gear bicycle, 26 inch", "good", 2, 12000, 6800, "Thane"),
        ("Red city bicycle", "good", 1, 8000, 5000, "Vashi"),
        ("Bicycle with basket", "used", 4, 7000, 2100, "Kurla"),
        ("Sports bicycle, new tyres", "new", 1, 15000, 11200, "Powai"),
    ],
    "Books": [
        ("Python books, set of 3", "good", 1, 1500, 800, "Andheri East"),
        ("Engineering maths book", "used", 3, 700, 220, "Dadar"),
        ("Exam guide, no marks inside", "new", 0, 900, 650, "Thane"),
        ("Data structures book", "good", 2, 800, 400, "Kurla"),
    ],
    "Furniture": [
        ("Wooden study chair", "good", 2, 3000, 1600, "Vashi"),
        ("Study table with drawer", "good", 3, 6000, 2900, "Thane"),
        ("Folding chair", "used", 4, 1200, 350, "Kurla"),
        ("Bookshelf, 4 levels", "new", 1, 4500, 3200, "Powai"),
    ],
}


class Command(BaseCommand):
    help = "Add sample categories and products"

    def handle(self, *args, **options):
        for category_name, rows in PRODUCTS.items():
            category, _ = Category.objects.get_or_create(name=category_name)
            for title, condition, age, original, price, area in rows:
                Product.objects.get_or_create(title=title, defaults={
                    "category": category, "condition": condition, "age_years": age,
                    "original_price": original, "price": price, "area": area,
                    "description": "Sample item for practice. You can check it first.",
                })
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Category.objects.count()} categories, {Product.objects.count()} products"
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
    code=[("market/admin.py", "@admin.register(Product)", 5, "Show products in the admin", ["`list_display` chooses the columns.", "`list_filter` adds filters on the right.", "`search_fields` adds a search box."]),
          ("market/management/commands/seed_demo.py", "def handle", 9, "Add the sample data", ["The outer loop makes a category, the inner loop its products.", "`get_or_create` avoids duplicate rows."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"],
    open="http://127.0.0.1:8000/admin/",
    build=["Register both models in `market/admin.py`.", "Create the folders `market/management/commands/`, each with an empty `__init__.py`.", "Write `seed_demo.py`.", "Run `python manage.py seed_demo`.", "Run `python manage.py createsuperuser` and choose your own username and password."],
    expected=["The terminal prints `Ready: 5 categories, 20 products`", "Categories and Products are listed in the admin", "Running the command again does not make duplicates"],
    mistakes=[("`Unknown command: 'seed_demo'`", "Check the folder names and both `__init__.py` files."),
              ("Password is not visible while typing", "This is normal. Type it and press Enter."),
              ("Models are missing in the admin", "Register them in `admin.py` and restart the server.")],
    task=["Register Category and Product in the admin.", "Create a superuser and log in.", "Write a seed_demo command that adds products.", "Add one more product from the admin panel."],
    done=["You can filter products by category in the admin", "Running seed_demo twice does not create duplicates"],
    extra="Add a new category called Musical instruments with four products.",
    quiz=[("Which command creates an admin user?", "python manage.py createsuperuser"),
          ("What does get_or_create do?", "It returns the row if it exists; otherwise it creates it."),
          ("Why do we use invented sample data?", "Real names and phone numbers of people must not be in a project.")])
