from django.contrib.auth.models import User
from django.core.files.base import File
from plantcare.models import Crop, Disease, LeafPhoto
from plantcare.services.checkup import run_checkup
from plantcare.services.photos import make_copy, open_photo

user = User.objects.create_user("demo", password="demo-pass-123")
for file_name, crop, note in [
    ("white_powder", "Mango", "Young leaf"), ("yellow", "Cotton", "Plant near the gate"),
    ("healthy", "Tomato", "Plant 1, top leaf"), ("brown_spots", "Tomato", "Plant 2, lower leaf"),
]:
    leaf = LeafPhoto(owner=user, crop=Crop.objects.get(name=crop), note=note)
    with open(f"samples/{file_name}_leaf.jpg", "rb") as f:
        leaf.photo.save("leaf.jpg", make_copy(open_photo(File(f))))
    run_checkup(leaf)
Disease.objects.create(owner=user, crop=Crop.objects.get(name="Tomato"), name="My note: bent stem", main_sign="other",
                       signs="Sample note: the stem bends after strong wind.", care="Tie the plant to a stick.")
