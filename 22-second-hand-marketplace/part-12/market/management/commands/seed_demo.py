"""Adds sample products. All prices are invented. Safe to run many times."""
from django.conf import settings
from django.core.files.base import File
from django.core.management.base import BaseCommand

from market.models import Category, Product, ProductPhoto
from market.services.photos import make_copy, open_photo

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

# The first product of each category gets a photo.
PHOTOS = {"Phones": "phone.jpg", "Laptops": "laptop.jpg", "Bicycles": "bicycle.jpg",
          "Books": "books.jpg", "Furniture": "chair.jpg"}


def add_photo(product, file_name):
    with open(settings.BASE_DIR / "samples" / file_name, "rb") as file:
        ProductPhoto(product=product).photo.save("photo.jpg", make_copy(open_photo(File(file))))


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
            first = Product.objects.get(title=rows[0][0])
            if not first.photos.exists():
                add_photo(first, PHOTOS[category_name])
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Category.objects.count()} categories, {Product.objects.count()} products"
        ))
