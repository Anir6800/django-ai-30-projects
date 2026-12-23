from datetime import timedelta
from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.base import File
from django.utils import timezone
from lostfound.models import Item, Message, Place
from lostfound.services.claims import make_claim
from lostfound.services.photos import fingerprint, make_copy, open_photo

today = timezone.localdate()
demo = User.objects.create_user("demo", password="demo-pass-123")
ravi = User.objects.create_user("ravi_sample"); meera = User.objects.create_user("meera_sample")


def add(owner, kind, title, category, colour, place, days, text, photo=None, contact=""):
    item = Item(owner=owner, kind=kind, title=title, category=category, colour=colour, description=text,
                place=Place.objects.get(name=place), date=today - timedelta(days=days), contact=contact)
    if photo:
        with open(settings.BASE_DIR / "samples" / photo, "rb") as f:
            picture = open_photo(File(f))
        item.photo_hash = fingerprint(picture)
        item.photo.save("photo.jpg", make_copy(picture), save=False)
    item.save()
    return item


ring = add(ravi, "found", "Keys on a ring", "keys", "grey", "Parking", 1, "Three silver keys with a red tag. Found beside a scooter.", "keys.jpg", "Sample phone: 90000 00002")
old = add(ravi, "found", "Blue ID card holder", "documents", "blue", "Library", 8, "Blue plastic holder with a sample ID card inside.", None, "Sample phone: 90000 00002")
old.returned = True; old.save()
add(demo, "lost", "Blue water bottle", "bottle", "blue", "Library", 3, "Blue steel water bottle with a grey cap. I left it on a table.", "lost_bottle.jpg", "Sample phone: 90000 00001")
bag = add(demo, "found", "Black college bag", "bag", "black", "Exam hall", 2, "Black bag with zips. There is a notebook inside.", "black_backpack.jpg", "Sample phone: 90000 00001")
add(demo, "lost", "My scooter keys", "keys", "grey", "Parking", 2, "Three silver keys with a small red tag.", None, "Sample phone: 90000 00001")
sent = make_claim(demo, ring, "One key is for a scooter and has a number on it.")
sent.status = "accepted"; sent.save()
Message.objects.create(claim=sent, sender=ravi, text="Yes, that is right. Please meet me at the main gate office.")
make_claim(meera, bag, "The notebook inside has a green cover and my roll number.")
