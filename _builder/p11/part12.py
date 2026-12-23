from common import MEDIA_SETTINGS, PHOTOS, SEND_PHOTO, add_sample, lesson
import samples

T = "captions/templates/captions/"

def code(o):
    M, V, F = "captions/models.py", "captions/views.py", "captions/forms.py"
    o.append("requirements.txt", "Pillow>=11.0\n")
    o.append("config/settings.py", MEDIA_SETTINGS)
    o.replace(M, '''    caption = models.TextField(''', '''    photo = models.ImageField(
        upload_to="posts/", blank=True, help_text="JPG, PNG or WEBP, up to 4 MB",
    )
    caption = models.TextField(''')
    o.run("manage.py", "makemigrations", "captions", "-n", "post_photo")
    o.write("captions/services/__init__.py", "")
    o.write("captions/services/photos.py", PHOTOS)
    o.replace(F, "from .models import Post\n", "from .models import Post\nfrom .services.photos import PhotoError, make_copy, open_photo\n")
    o.replace(F, '"mood", "caption", "hashtags"]\n        help_texts = {"hashtags": "Example: #travel #weekend"}\n        widgets = {"caption": forms.Textarea(attrs={"rows": 3})}', '''"mood", "photo", "caption", "hashtags"]
        help_texts = {
            "caption": "Leave it empty if you want suggestions.",
            "hashtags": "Example: #travel #weekend",
        }
        widgets = {
            "caption": forms.Textarea(attrs={"rows": 3}),
            "photo": forms.FileInput(attrs={"accept": "image/*"}),
        }''')
    o.replace(F, '''        return " ".join(tags)
''', '''        return " ".join(tags)

    def clean_photo(self):
        file = self.cleaned_data["photo"]
        if "photo" not in self.changed_data or not file:
            return file  # no new photo was chosen
        try:
            return make_copy(open_photo(file))
        except PhotoError as error:
            raise forms.ValidationError(str(error))
''')
    o.replace(V, "from django.shortcuts", "from django.http import FileResponse, Http404\nfrom django.shortcuts")
    o.replace(V, '''    form = PostForm(request.POST or None)
''', '''    form = PostForm(request.POST or None, request.FILES or None)
''')
    o.replace(V, '''    form = PostForm(request.POST or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
''', '''    old_photo = post.photo.name
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        if old_photo and old_photo != post.photo.name:
            post.photo.storage.delete(old_photo)  # remove the replaced file
''')
    o.replace(V, '''        post.delete()
''', '''        if post.photo:
            post.photo.delete(save=False)  # remove the file from the disk too
        post.delete()
''')
    o.append(V, SEND_PHOTO + '''

def post_photo(request, pk):
    return send_photo(get_object_or_404(Post.objects.visible_to(request.user), pk=pk).photo)
''')
    o.replace("captions/urls.py", '''name="post_delete"),
''', '''name="post_delete"),
    path("posts/<int:pk>/photo/", views.post_photo, name="post_photo"),
''')
    o.write(T + "_photo.html", '''
{% if post.photo %}
  <img class="post-photo" src="{% url 'post_photo' post.pk %}" alt="Photo: {{ post.title }}">
{% else %}
  <div class="post-photo no-photo">No photo</div>
{% endif %}
''')
    o.replace(T + "post_list.html", '''    <div class="card h-100">
''', '''    <div class="card h-100 overflow-hidden">
      {% include "captions/_photo.html" %}
''')
    D = T + "post_detail.html"
    o.replace(D, '''<div class="card mt-3">
  <div class="card-body">
''', '''<div class="card mt-3 overflow-hidden">
  <div class="row g-0">
  <div class="col-md-6">{% include "captions/_photo.html" %}</div>
  <div class="card-body col-md-6">
''')
    o.replace(D, '''  </div>
</div>
{% endblock %}''', '''  </div>
  </div>
</div>
{% endblock %}''')
    o.append("captions/static/captions/style.css", '''
.post-photo { width: 100%; height: 190px; object-fit: cover; }
.col-md-6 > .post-photo { height: 100%; min-height: 300px; max-height: 420px; }
.no-photo { display: grid; place-items: center; background: #e2e8f0; color: #475569; }
''')
    S = "captions/management/commands/seed_demo.py"
    o.replace(S, "from django.core.management", "from django.conf import settings\nfrom django.core.files.base import File\nfrom django.core.management")
    o.replace(S, "from captions.models import Post, Topic\n", "from captions.models import Post, Topic\nfrom captions.services.photos import make_copy, open_photo\n")
    o.replace(S, '''

class Command(BaseCommand):''', '''
PHOTOS = {
    "Sunset on the hill": "sunset.jpg",
    "Lunch made by me": "food.jpg",
    "Evening on the beach": "beach.jpg",
}


class Command(BaseCommand):''')
    o.replace(S, "            Post.objects.get_or_create(", "            post, _ = Post.objects.get_or_create(")
    o.replace(S, '''"hashtags": topic.hashtags,
            })
''', '''"hashtags": topic.hashtags,
            })
            if title in PHOTOS and not post.photo:
                with open(settings.BASE_DIR / "samples" / PHOTOS[title], "rb") as file:
                    post.photo.save("photo.jpg", make_copy(open_photo(File(file))))
''')
    for name in ("sunset", "food", "beach"):
        add_sample(o, f"samples/{name}.jpg", getattr(samples, name))

LESSON = lesson(
    title="Upload and check photos",
    goal="Add a photo to each post, check it safely and show it only to the right people.",
    outcomes=["Accept photo uploads", "Check type and size, and remove hidden data", "Send photos through a view"],
    analogy="A guard at the gate does not trust the label on a box. He opens it and looks inside. We also open every photo to be sure that it is really a photo.",
    concepts=[("Pillow", "A Python library that opens, changes and saves pictures."),
              ("Hidden photo data", "Phones save the time and place inside a photo. Our new copy does not have it."),
              ("ImageField", "A model field for pictures. The file goes to the disk, and its name goes to the database.")],
    code=[("captions/services/photos.py", "uploaded_file.seek(0)", 6, "Open the photo safely", ["Only JPG, PNG and WEBP are allowed.", "`convert` reads every pixel, so a damaged file is found here.", "Never trust only the file name."]),
          ("captions/services/photos.py", "def make_copy", 7, "Save a clean copy", ["The copy is at most 1200 pixels wide or high.", "Hidden data such as the location is gone.", "`uuid4` gives a file name nobody can guess."]),
          ("captions/forms.py", "def clean_photo", 8, "Use both steps in the form", ["When you edit a post and choose no new photo, the old one stays.", "A photo problem becomes a friendly form error."])],
    open="http://127.0.0.1:8000/posts/add/",
    build=["Run `pip install Pillow` and add it to `requirements.txt`.", "Set `MEDIA_ROOT` in settings.", "Add `photo` to `Post`, then migrate.", "Write `services/photos.py`.", "Add `clean_photo` to the form and pass `request.FILES` in the views.", "Write the `post_photo` view that sends the photo.", "Test with `samples/sunset.jpg`."],
    expected=["Your post shows its photo in the list and on its page", "A text file renamed to `.jpg` is refused", "Another user cannot open the photo address of your post"],
    mistakes=[("The photo is not saved", "Add `enctype=\"multipart/form-data\"` to the form and `request.FILES` to the view."),
              ("`Cannot use ImageField because Pillow is not installed`", "Run `pip install Pillow` in the virtual environment."),
              ("The photo is a broken picture on the page", "Check the `post_photo` URL.")],
    task=["Add a photo field to Post.", "Accept only JPG, PNG and WEBP photos up to 4 MB.", "Save a smaller copy without hidden data.", "Show the photo only to users who may see the post.", "Delete the file when the post is deleted."],
    done=["The sunset photo is visible on the post page", "A fake .jpg file is refused with a clear message"],
    extra="Show a preview of the chosen photo before the form is sent.",
    quiz=[("Where does Django put uploaded files in a request?", "request.FILES"),
          ("Why do we open the photo and not only check its name?", "Anyone can rename a file to .jpg."),
          ("Why do we remove hidden data from photos?", "It can contain the exact place where the photo was taken.")])
