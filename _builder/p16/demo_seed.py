from django.contrib.auth.models import User
from outfits.models import City, ClothingItem
from outfits.services.make_plan import make_plan

user = User.objects.create_user("demo", password="demo-pass-123")
for name, kind, colour, warmth, rain, occasions in [("My College Hoodie", "outer", "blue", 3, False, "college, home"), ("My Pink Kurti", "top", "pink", 1, False, "college, festival"), ("My Running Shoes", "shoes", "white", 2, False, "sport, college")]:
    ClothingItem.objects.create(owner=user, name=name, kind=kind, colour=colour, warmth=warmth, rain_safe=rain, occasions=occasions)
for city, occasion in [("Delhi", "college"), ("Jaipur", "sport"), ("Shimla", "college"), ("Chennai", "festival"), ("Mumbai", "office")]:
    make_plan(user, City.objects.get(name=city), occasion, source="sample")
