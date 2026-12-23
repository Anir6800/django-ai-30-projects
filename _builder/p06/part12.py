from common import MEDIA_SETTINGS, PHOTOS, SEND_PHOTO, add_sample, lesson, nav
from text import P
import samples

T = "plantcare/templates/plantcare/"

def code(o):
    M, V, F = "plantcare/models.py", "plantcare/views.py", "plantcare/forms.py"
    o.append("requirements.txt", "Pillow>=11.0\n")
    o.append("config/settings.py", MEDIA_SETTINGS)
    o.append(M, '''

class LeafPhoto(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="leaves"
    )
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE)
    note = models.CharField(max_length=120, blank=True, help_text="Example: Lower leaf, plant 3")
    photo = models.ImageField(upload_to="leaves/", help_text="JPG, PNG or WEBP, up to 4 MB")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at", "-id"]

    def __str__(self):
        return f"{self.crop} leaf ({self.note})" if self.note else f"{self.crop} leaf"
''')
    o.run("manage.py", "makemigrations", "plantcare", "-n", "leaf_photo")
    o.write("plantcare/services/__init__.py", "")
    o.write("plantcare/services/photos.py", PHOTOS)
    o.replace(F, "from .models import Disease\n", "from .models import Disease, LeafPhoto\nfrom .services.photos import PhotoError, make_copy, open_photo\n")
    o.append(F, '''

class LeafForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = LeafPhoto
        fields = ["crop", "note", "photo"]
        widgets = {"photo": forms.FileInput(attrs={"accept": "image/*"})}

    def clean_photo(self):
        try:
            return make_copy(open_photo(self.cleaned_data["photo"]))
        except PhotoError as error:
            raise forms.ValidationError(str(error))
''')
    o.replace(V, "from django.shortcuts", "from django.http import FileResponse, Http404\nfrom django.shortcuts")
    o.replace(V, "import DiseaseForm, SignUpForm\nfrom .models import Disease\n", "import DiseaseForm, LeafForm, SignUpForm\nfrom .models import Disease, LeafPhoto\n")
    o.append(V, SEND_PHOTO + '''

@login_required
def leaf_list(request):
    leaves = request.user.leaves.select_related("crop")
    return render(request, "plantcare/leaf_list.html", {"leaves": leaves})


@login_required
def leaf_upload(request):
    form = LeafForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        leaf = form.save(commit=False)
        leaf.owner = request.user
        leaf.save()
        messages.success(request, "Photo uploaded.")
        return redirect("leaf_detail", pk=leaf.pk)
    context = {"form": form, "heading": "Upload a leaf photo", "button": "Upload"}
    return render(request, "plantcare/leaf_upload.html", context)


@login_required
def leaf_detail(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    return render(request, "plantcare/leaf_detail.html", {"leaf": leaf})


@login_required
def leaf_photo(request, pk):
    return send_photo(get_object_or_404(LeafPhoto, pk=pk, owner=request.user).photo)


@login_required
def leaf_delete(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    if request.method == "POST":
        leaf.photo.delete(save=False)  # remove the file from the disk too
        leaf.delete()
        messages.success(request, "Photo deleted.")
        return redirect("leaf_list")
    return render(request, "plantcare/confirm_delete.html", {"object": leaf})
''')
    o.replace("plantcare/urls.py", '''name="disease_delete"),
''', '''name="disease_delete"),
    path("leaves/", views.leaf_list, name="leaf_list"),
    path("leaves/upload/", views.leaf_upload, name="leaf_upload"),
    path("leaves/<int:pk>/", views.leaf_detail, name="leaf_detail"),
    path("leaves/<int:pk>/photo/", views.leaf_photo, name="leaf_photo"),
    path("leaves/<int:pk>/delete/", views.leaf_delete, name="leaf_delete"),
''')
    o.write(T + "leaf_upload.html", '''
{% extends "plantcare/base.html" %}

{% block title %}Upload a leaf | Plant Doctor{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-lg-7">
    <h1 class="h3">{{ heading }}</h1>
    <form method="post" enctype="multipart/form-data" class="card card-body">
      {% csrf_token %}
      {% include "plantcare/_fields.html" %}
      <button class="btn btn-brand" type="submit">{{ button }}</button>
    </form>
  </div>
  <div class="col-lg-5">
    <div class="card card-body mt-lg-5">
      <h2 class="h5">For a good photo</h2>
      <ul class="mb-0">
        <li>Take one leaf only and fill the photo with it.</li>
        <li>Use daylight, but not direct sun. Shine looks like white powder.</li>
        <li>Put the leaf on a grey or dark surface, not on white paper.</li>
        <li>Do not include people or house numbers in the photo.</li>
      </ul>
    </div>
  </div>
</div>
{% endblock %}
''')
    o.write(T + "leaf_list.html", '''
{% extends "plantcare/base.html" %}

{% block title %}My leaves | Plant Doctor{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">My leaf photos</h1>
  <a class="btn btn-brand" href="{% url 'leaf_upload' %}">Upload photo</a>
</div>
<div class="row g-3">
  {% for leaf in leaves %}
  <div class="col-6 col-lg-3">
    <a class="card h-100 overflow-hidden text-decoration-none" href="{% url 'leaf_detail' leaf.pk %}">
      <img class="leaf-photo" src="{% url 'leaf_photo' leaf.pk %}" alt="Photo of a {{ leaf.crop }} leaf">
      <div class="card-body">
        <strong>{{ leaf.crop }}</strong>
        <div class="small text-secondary">{{ leaf.note|default:"No note" }}</div>
        <div class="small text-secondary">{{ leaf.uploaded_at|date:"d M Y" }}</div>
      </div>
    </a>
  </div>
  {% empty %}
  <p>You have not uploaded a leaf photo yet.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "leaf_detail.html", '''
{% extends "plantcare/base.html" %}

{% block title %}{{ leaf }} | Plant Doctor{% endblock %}

{% block content %}
<a href="{% url 'leaf_list' %}">Back to my leaf photos</a>
<div class="card mt-3 overflow-hidden">
  <div class="row g-0">
    <div class="col-md-6">
      <img class="leaf-photo large" src="{% url 'leaf_photo' leaf.pk %}" alt="Photo of a {{ leaf.crop }} leaf">
    </div>
    <div class="col-md-6 card-body">
      <h1 class="h3">{{ leaf.crop }} leaf</h1>
      <p>{{ leaf.note|default:"No note" }}</p>
      <p class="text-secondary">Uploaded {{ leaf.uploaded_at|date:"d M Y" }}</p>
      <a class="btn btn-outline-danger btn-sm" href="{% url 'leaf_delete' leaf.pk %}">Delete</a>
    </div>
  </div>
</div>
{% endblock %}
''')
    o.append("plantcare/static/plantcare/style.css", '''
.leaf-photo { width: 100%; height: 170px; object-fit: cover; }
.leaf-photo.large { height: 340px; }
''')
    nav(o, P, "My leaves", "leaf_list")
    o.replace("plantcare/admin.py", "import Crop, Disease", "import Crop, Disease, LeafPhoto")
    o.append("plantcare/admin.py", '''

@admin.register(LeafPhoto)
class LeafPhotoAdmin(admin.ModelAdmin):
    list_display = ["crop", "owner", "note", "uploaded_at"]
''')
    for name, draw in (("healthy", samples.HEALTHY), ("brown_spots", samples.BROWN), ("yellow", samples.YELLOW), ("white_powder", samples.WHITE)):
        add_sample(o, f"samples/{name}_leaf.jpg", draw)

LESSON = lesson(
    title="Upload and check leaf photos",
    goal="Let a user upload a leaf photo, check it safely and keep it private.",
    outcomes=["Accept photo uploads", "Check type and size with Pillow", "Send private photos through a view"],
    analogy="A guard at the gate does not trust the label on a box. He opens it and looks inside. We also open every photo to be sure that it is really a photo.",
    concepts=[("Pillow", "A Python library that opens, changes and saves pictures."),
              ("Hidden photo data", "Phones save the time and place inside a photo. Our new copy does not have it."),
              ("Private file", "A file that only its owner can open. A view checks the user first.")],
    code=[("plantcare/services/photos.py", "uploaded_file.seek(0)", 6, "Open the photo safely", ["Only JPG, PNG and WEBP are allowed.", "`convert` reads every pixel, so a damaged file is found here.", "Never trust only the file name."]),
          ("plantcare/services/photos.py", "def make_copy", 7, "Save a clean copy", ["The copy is at most 1200 pixels wide or high.", "Hidden data such as the location is gone.", "`uuid4` gives a file name nobody can guess."]),
          ("plantcare/views.py", "def leaf_photo", 2, "Send the photo only to its owner", ["The search includes `owner=request.user`.", "The media folder itself is never public."])],
    open="http://127.0.0.1:8000/leaves/upload/",
    build=["Run `pip install Pillow` and add it to `requirements.txt`.", "Set `MEDIA_ROOT` in settings.", "Create the `LeafPhoto` model and migrate.", "Write `services/photos.py`.", "Create `LeafForm`, the five views and their URLs.", "Create the three templates.", "Test with the photos in the `samples` folder."],
    expected=["Your leaf photo is visible on its page", "A text file renamed to `.jpg` is refused", "Another user gets a 404 for your photo address"],
    mistakes=[("`This field is required` for the photo", "Add `enctype=\"multipart/form-data\"` to the form tag."),
              ("`Cannot use ImageField because Pillow is not installed`", "Run `pip install Pillow` in the virtual environment."),
              ("The photo is a broken picture on the page", "Check the `leaf_photo` URL and that you are logged in.")],
    task=["Create a LeafPhoto model with a photo field.", "Accept only JPG, PNG and WEBP photos up to 4 MB.", "Save a smaller copy without hidden data.", "Show the photo only to its owner.", "Delete the file when the row is deleted."],
    done=["The sample leaf photo is visible on the page", "Other users cannot open your photo"],
    extra="Show a preview of the chosen photo before the form is sent.",
    quiz=[("Where does Django put uploaded files in a request?", "request.FILES"),
          ("Why do we open the photo and not only check its name?", "Anyone can rename a file to .jpg."),
          ("Why do we remove hidden data from photos?", "It can contain the exact place where the photo was taken.")])
