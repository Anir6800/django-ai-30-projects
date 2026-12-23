from django.contrib.auth.models import User
from django.core.files.base import File
from market.models import Category, Product, ProductPhoto
from market.services import offers
from market.services.ai import write_description
from market.services.photos import make_copy, open_photo

demo = User.objects.create_user("demo", password="demo-pass-123")
ravi = User.objects.create_user("ravi_sample")   # no password, so nobody can log in as this user
meena = User.objects.create_user("meena_sample")


def add(owner, title, category, condition, age, original, price, area, photo):
    product = Product.objects.create(
        owner=owner, title=title, category=Category.objects.get(name=category), condition=condition,
        age_years=age, original_price=original, price=price, area=area, contact="90000 00001 (sample number)")
    with open(f"samples/{photo}.jpg", "rb") as f:
        ProductPhoto(product=product).photo.save("photo.jpg", make_copy(open_photo(File(f))))
    product.description = write_description(product)[0]
    product.save()
    return product


chair = add(demo, "Chair for a small room", "Furniture", "good", 2, 2500, 1300, "Vashi", "chair")
bicycle = add(demo, "My college bicycle", "Bicycles", "good", 2, 10000, 5600, "Thane", "bicycle")
laptop = add(ravi, "Laptop for students", "Laptops", "good", 2, 50000, 29000, "Dadar", "laptop")
books = add(ravi, "Django and Python books", "Books", "good", 1, 1800, 1000, "Kurla", "books")

sold = offers.make_offer(ravi, chair, 1000)
offers.counter(sold, demo, 1200)
offers.accept(sold, ravi)
offers.pretend_pay(sold, ravi)
offers.make_offer(ravi, bicycle, 4800)
mine = offers.make_offer(demo, laptop, 25000)
offers.counter(mine, ravi, 27500)
old = offers.make_offer(meena, bicycle, 3000)
offers.close(old, meena)
