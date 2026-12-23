from common import MEDIA_SETTINGS, PHOTOS, SEND_PHOTO, add_sample, lesson
import samples

T = "lostfound/templates/lostfound/"

def code(o):
    M, V, F = "lostfound/models.py", "lostfound/views.py", "lostfound/forms.py"
    o.append("requirements.txt", "Pillow>=11.0\n")
    o.append("config/settings.py", MEDIA_SETTINGS)
    o.replace(M, '''        help_text="Phone or email. Other users cannot see this.",
    )
''', '''        help_text="Phone or email. Other users cannot see this.",
    )
    photo = models.ImageField(
        upload_to="items/", blank=True, help_text="JPG, PNG or WEBP, up to 4 MB",
    )
    photo_hash = models.CharField(max_length=16, blank=True, editable=False)
''')
    o.run("manage.py", "makemigrations", "lostfound", "-n", "item_photo")
    o.write("lostfound/services/__init__.py", "")
    o.write("lostfound/services/photos.py", PHOTOS + '''

def fingerprint(photo):
    """Average hash: 64 bright-or-dark answers, saved as 16 letters."""
    small = photo.convert("L").resize((8, 8))
    pixels = list(small.tobytes())  # 64 numbers, 0 is black and 255 is white
    average = sum(pixels) / 64
    bits = "".join("1" if pixel > average else "0" for pixel in pixels)
    return f"{int(bits, 2):016x}"
''')
    o.replace(F, "from .models import Item\n", "from .models import Item\nfrom .services.photos import PhotoError, fingerprint, make_copy, open_photo\n")
    o.replace(F, '"description", "contact"]', '"description", "contact", "photo"]')
    o.replace(F, '''            "description": forms.Textarea(attrs={"rows": 4}),
''', '''            "description": forms.Textarea(attrs={"rows": 4}),
            "photo": forms.FileInput(attrs={"accept": "image/*"}),
''')
    o.replace(F, '''            raise forms.ValidationError("Please write at least 20 characters.")
        return text
''', '''            raise forms.ValidationError("Please write at least 20 characters.")
        return text

    def clean_photo(self):
        file = self.cleaned_data["photo"]
        if "photo" not in self.changed_data or not file:
            return file  # no new photo was chosen
        try:
            photo = open_photo(file)
        except PhotoError as error:
            raise forms.ValidationError(str(error))
        self.instance.photo_hash = fingerprint(photo)
        return make_copy(photo)
''')
    o.replace(V, "from django.shortcuts", "from django.http import FileResponse, Http404\nfrom django.shortcuts")
    o.replace(V, '''    form = ItemForm(request.POST or None)
''', '''    form = ItemForm(request.POST or None, request.FILES or None)
''')
    o.replace(V, '''    form = ItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
''', '''    old_photo = item.photo.name
    form = ItemForm(request.POST or None, request.FILES or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        if old_photo and old_photo != item.photo.name:
            item.photo.storage.delete(old_photo)  # remove the replaced file
''')
    o.replace(V, '''        item.delete()
''', '''        if item.photo:
            item.photo.delete(save=False)  # remove the file from the disk too
        item.delete()
''')
    o.append(V, SEND_PHOTO + '''

@login_required
def item_photo(request, pk):
    return send_photo(get_object_or_404(Item, pk=pk).photo)
''')
    o.replace("lostfound/urls.py", '''name="item_delete"),
''', '''name="item_delete"),
    path("items/<int:pk>/photo/", views.item_photo, name="item_photo"),
''')
    o.write(T + "_photo.html", '''
{% if item.photo and user.is_authenticated %}
  <img class="item-photo" src="{% url 'item_photo' item.pk %}" alt="Photo of {{ item.title }}">
{% elif item.photo %}
  <div class="item-photo no-photo">Login to see the photo</div>
{% else %}
  <div class="item-photo no-photo">No photo</div>
{% endif %}
''')
    o.replace(T + "item_list.html", '''    <div class="card h-100">
''', '''    <div class="card h-100 overflow-hidden">
      {% include "lostfound/_photo.html" %}
''')
    o.replace(T + "item_detail.html", '''<div class="card mt-3">
  <div class="card-body">
''', '''<div class="card mt-3 overflow-hidden">
  <div class="row g-0">
  <div class="col-md-5">{% include "lostfound/_photo.html" %}</div>
  <div class="card-body col-md-7">
''')
    o.replace(T + "item_detail.html", '''  </div>
</div>
{% endblock %}''', '''  </div>
  </div>
</div>
{% endblock %}''')
    o.append("lostfound/static/lostfound/style.css", '''
.item-photo { width: 100%; height: 190px; object-fit: cover; }
.col-md-5 .item-photo { height: 100%; min-height: 260px; }
.no-photo { display: grid; place-items: center; background: #e2e8f0; color: #475569; }
''')
    S = "lostfound/management/commands/seed_demo.py"
    o.replace(S, "from django.core.management", "from django.conf import settings\nfrom django.core.files.base import File\nfrom django.core.management")
    o.replace(S, "from lostfound.models import Item, Place\n", "from lostfound.models import Item, Place\nfrom lostfound.services.photos import fingerprint, make_copy, open_photo\n")
    o.replace(S, '''

class Command(BaseCommand):''', '''
PHOTOS = {
    "Blue bottle with a star sticker": "found_bottle.jpg",
    "Black backpack": "black_backpack.jpg",
    "Bunch of keys": "keys.jpg",
}


def add_photo(item, file_name):
    with open(settings.BASE_DIR / "samples" / file_name, "rb") as file:
        photo = open_photo(File(file))
    item.photo_hash = fingerprint(photo)
    item.photo.save("photo.jpg", make_copy(photo))


class Command(BaseCommand):''')
    o.replace(S, '''            Item.objects.get_or_create(''', '''            item, _ = Item.objects.get_or_create(''')
    o.replace(S, '''today - timedelta(days=days),
            })
''', '''today - timedelta(days=days),
            })
            if title in PHOTOS and not item.photo:
                add_photo(item, PHOTOS[title])
''')
    add_sample(o, "samples/found_bottle.jpg", lambda p: samples.bottle(p, x=60, shade=8, seed=2, star=True))
    add_sample(o, "samples/lost_bottle.jpg", lambda p: samples.bottle(p, x=0, seed=1))
    add_sample(o, "samples/black_backpack.jpg", samples.bag)
    add_sample(o, "samples/keys.jpg", samples.keys)

LESSON = lesson(
    title="Upload and check photos",
    goal="Add a photo to each item, check it safely and save a small fingerprint of it for matching.",
    outcomes=["Accept photo uploads", "Check type and size, and remove hidden data", "Make a photo fingerprint with Pillow"],
    analogy="A guard at the gate does not trust the label on a box. He opens it and looks inside. We also open every photo to be sure that it is really a photo.",
    concepts=[("Pillow", "A Python library that opens, changes and saves pictures."),
              ("Hidden photo data", "Phones save the time and place inside a photo. Our new copy does not have it."),
              ("Average hash", "A short code for how a photo looks. Similar photos get similar codes.")],
    code=[("lostfound/services/photos.py", "    try:\n"[:8], 9, "Open the photo safely", ["Only JPG, PNG and WEBP are allowed.", "`convert` reads every pixel, so a damaged file is found here.", "Never trust only the file name."]),
          ("lostfound/services/photos.py", "def make_copy", 7, "Save a clean copy", ["The copy is at most 1200 pixels wide or high.", "Hidden data such as the location is gone.", "`uuid4` gives a file name nobody can guess."]),
          ("lostfound/services/photos.py", "def fingerprint", 7, "The photo fingerprint", ["Make the photo grey and only 8 x 8 pixels.", "Each pixel answers one question: is it brighter than the average?"])],
    open="http://127.0.0.1:8000/items/add/",
    build=["Run `pip install Pillow` and add it to `requirements.txt`.", "Set `MEDIA_ROOT` in settings.", "Add `photo` and `photo_hash` to `Item`, then migrate.", "Write `services/photos.py`.", "Add `clean_photo` to the form and pass `request.FILES` in the views.", "Write the `item_photo` view that sends the photo.", "Test with `samples/lost_bottle.jpg`."],
    expected=["Your item shows its photo in the list and on its page", "A text file renamed to `.jpg` is refused", "Guests see `Login to see the photo`"],
    mistakes=[("The photo is not saved", "Add `enctype=\"multipart/form-data\"` to the form and `request.FILES` to the view."),
              ("`Cannot use ImageField because Pillow is not installed`", "Run `pip install Pillow` in the virtual environment."),
              ("The photo is a broken picture on the page", "Check the `item_photo` URL and log in first.")],
    task=["Add a photo field to Item.", "Accept only JPG, PNG and WEBP photos up to 4 MB.", "Save a smaller copy without hidden data.", "Show the photo only to logged-in users.", "Delete the file when the item is deleted."],
    done=["The sample bottle photo is visible on the item page", "A fake .jpg file is refused with a clear message"],
    extra="Show a preview of the chosen photo before the form is sent.",
    quiz=[("Where does Django put uploaded files in a request?", "request.FILES"),
          ("Why do we open the photo and not only check its name?", "Anyone can rename a file to .jpg."),
          ("Why do we remove hidden data from photos?", "It can contain the exact place where the photo was taken.")])
LESSON["code"][0] = ("lostfound/services/photos.py", "uploaded_file.seek(0)", 6, *LESSON["code"][0][3:])
