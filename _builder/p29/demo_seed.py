from django.contrib.auth.models import User
from django.core.files.base import File
from plantid.models import LeafPhoto
from plantid.services.photos import make_copy, open_photo
from plantid.services.search import run_identification

user = User.objects.create_user("demo", password="demo-pass-123")
for file_name, note, shape, edge, size, smell, choose in [
    ("mango", "Garden of a friend", "long", "smooth", "large", "", True),
    ("money_plant", "Pot at the window", "heart", "smooth", "medium", "no", True),
    ("neem", "Near the bus stop", "feather", "toothed", "medium", "no", True),
    ("hibiscus", "Near the college gate", "oval", "toothed", "medium", "no", False),
]:
    leaf = LeafPhoto(owner=user, note=note, leaf_shape=shape, leaf_edge=edge, leaf_size=size, leaf_smell=smell)
    with open(f"samples/{file_name}_leaf.jpg", "rb") as f:
        leaf.photo.save("leaf.jpg", make_copy(open_photo(File(f))))
    result = run_identification(leaf)
    if choose:
        result.chosen_plant = result.matches.first().plant
        result.save()
