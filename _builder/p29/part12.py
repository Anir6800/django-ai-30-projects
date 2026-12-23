from common import MEDIA_SETTINGS, PHOTOS, SEND_PHOTO, add_sample, lesson, nav
from text import P
import samples

T = "plantid/templates/plantid/"

def code(o):
    M, V, F = "plantid/models.py", "plantid/views.py", "plantid/forms.py"
    o.append("requirements.txt", "Pillow>=11.0\n")
    o.append("config/settings.py", MEDIA_SETTINGS)
    o.append(M, '''

NOT_SURE = [("", "Not sure")]


class LeafPhoto(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="leaves"
    )
    photo = models.ImageField(upload_to="leaves/", help_text="JPG, PNG or WEBP, up to 4 MB")
    leaf_shape = models.CharField(max_length=10, choices=NOT_SURE + SHAPES, blank=True)
    leaf_edge = models.CharField(max_length=10, choices=NOT_SURE + EDGES, blank=True)
    leaf_size = models.CharField(
        max_length=10, choices=NOT_SURE + SIZES, blank=True, help_text="Measure with a ruler",
    )
    leaf_smell = models.CharField(
        max_length=5, choices=NOT_SURE + SMELLS, blank=True,
        help_text="Rub only plants that you know are safe to touch",
    )
    note = models.CharField(max_length=100, blank=True, help_text="Example: Near the college gate")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at", "-id"]

    def __str__(self):
        return self.note or "Leaf photo"
''')
    o.run("manage.py", "makemigrations", "plantid", "-n", "leaf_photo")
    o.write("plantid/services/__init__.py", "")
    o.write("plantid/services/photos.py", PHOTOS)
    o.replace(F, "from .models import Plant\n", "from .models import LeafPhoto, Plant\nfrom .services.photos import PhotoError, make_copy, open_photo\n")
    o.append(F, '''

class AnswerForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = LeafPhoto
        fields = ["leaf_shape", "leaf_edge", "leaf_size", "leaf_smell", "note"]


class LeafForm(AnswerForm):
    """The same questions plus the photo."""

    class Meta(AnswerForm.Meta):
        fields = ["photo", *AnswerForm.Meta.fields]
        widgets = {"photo": forms.FileInput(attrs={"accept": "image/*"})}

    def clean_photo(self):
        try:
            return make_copy(open_photo(self.cleaned_data["photo"]))
        except PhotoError as error:
            raise forms.ValidationError(str(error))
''')
    o.replace(V, "from django.shortcuts", "from django.http import FileResponse, Http404\nfrom django.shortcuts")
    o.replace(V, "import PlantForm, SignUpForm\nfrom .models import Plant\n", "import AnswerForm, LeafForm, PlantForm, SignUpForm\nfrom .models import LeafPhoto, Plant\n")
    o.append(V, SEND_PHOTO + '''

@login_required
def leaf_list(request):
    return render(request, "plantid/leaf_list.html", {"leaves": request.user.leaves.all()})


@login_required
def leaf_upload(request):
    form = LeafForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        leaf = form.save(commit=False)
        leaf.owner = request.user
        leaf.save()
        messages.success(request, "Photo uploaded.")
        return redirect("leaf_detail", pk=leaf.pk)
    return render(request, "plantid/leaf_upload.html", {"form": form})


@login_required
def leaf_detail(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    return render(request, "plantid/leaf_detail.html", {"leaf": leaf})


@login_required
def leaf_update(request, pk):
    leaf = get_object_or_404(LeafPhoto, pk=pk, owner=request.user)
    form = AnswerForm(request.POST or None, instance=leaf)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("leaf_detail", pk=leaf.pk)
    return render(request, "plantid/form.html", {"form": form, "heading": "Change your answers"})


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
    return render(request, "plantid/confirm_delete.html", {"object": leaf})
''')
    o.replace("plantid/urls.py", '''name="plant_delete"),
''', '''name="plant_delete"),
    path("leaves/", views.leaf_list, name="leaf_list"),
    path("leaves/upload/", views.leaf_upload, name="leaf_upload"),
    path("leaves/<int:pk>/", views.leaf_detail, name="leaf_detail"),
    path("leaves/<int:pk>/answers/", views.leaf_update, name="leaf_update"),
    path("leaves/<int:pk>/photo/", views.leaf_photo, name="leaf_photo"),
    path("leaves/<int:pk>/delete/", views.leaf_delete, name="leaf_delete"),
''')
    o.write(T + "leaf_upload.html", '''
{% extends "plantid/base.html" %}

{% block title %}Upload a leaf | Leaf Finder{% endblock %}

{% block content %}
<div class="row g-4">
  <div class="col-lg-7">
    <h1 class="h3">Upload a leaf photo</h1>
    <form method="post" enctype="multipart/form-data" class="card card-body">
      {% csrf_token %}
      {% include "plantid/_fields.html" %}
      <button class="btn btn-brand" type="submit">Upload</button>
    </form>
  </div>
  <div class="col-lg-5">
    <div class="card card-body mt-lg-5">
      <h2 class="h5">For a good result</h2>
      <ul class="mb-0">
        <li>Take one leaf and put it on a grey or dark surface.</li>
        <li>Use daylight, but not direct sun.</li>
        <li>Look at the edge from close up. Are there small teeth?</li>
        <li>Choose Not sure when you do not know. A guess can give a wrong plant.</li>
        <li>Do not touch a plant that you do not know, because some plants hurt the skin.</li>
      </ul>
    </div>
  </div>
</div>
{% endblock %}
''')
    o.write(T + "leaf_list.html", '''
{% extends "plantid/base.html" %}

{% block title %}My leaves | Leaf Finder{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">My leaf photos</h1>
  <a class="btn btn-brand" href="{% url 'leaf_upload' %}">Upload photo</a>
</div>
<div class="row g-3">
  {% for leaf in leaves %}
  <div class="col-6 col-lg-3">
    <a class="card h-100 overflow-hidden text-decoration-none" href="{% url 'leaf_detail' leaf.pk %}">
      <img class="leaf-photo" src="{% url 'leaf_photo' leaf.pk %}" alt="{{ leaf }}">
      <div class="card-body">
        <strong>{{ leaf }}</strong>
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
{% extends "plantid/base.html" %}

{% block title %}{{ leaf }} | Leaf Finder{% endblock %}

{% block content %}
<a href="{% url 'leaf_list' %}">Back to my leaf photos</a>
<div class="card mt-3 overflow-hidden">
  <div class="row g-0">
    <div class="col-md-6">
      <img class="leaf-photo large" src="{% url 'leaf_photo' leaf.pk %}" alt="{{ leaf }}">
    </div>
    <div class="col-md-6 card-body">
      <h1 class="h3">{{ leaf }}</h1>
      <h2 class="h6">Your answers</h2>
      <ul>
        <li>Shape: {{ leaf.get_leaf_shape_display }}</li>
        <li>Edge: {{ leaf.get_leaf_edge_display }}</li>
        <li>Size: {{ leaf.get_leaf_size_display }}</li>
        <li>Smell: {{ leaf.get_leaf_smell_display }}</li>
      </ul>
      <a class="btn btn-outline-secondary btn-sm" href="{% url 'leaf_update' leaf.pk %}">Change answers</a>
      <a class="btn btn-outline-danger btn-sm" href="{% url 'leaf_delete' leaf.pk %}">Delete</a>
    </div>
  </div>
</div>
{% endblock %}
''')
    o.append("plantid/static/plantid/style.css", '''
.leaf-photo { width: 100%; height: 170px; object-fit: cover; }
.leaf-photo.large { height: 340px; }
''')
    nav(o, P, "My leaves", "leaf_list")
    o.replace("plantid/admin.py", "import Plant, PlantType", "import LeafPhoto, Plant, PlantType")
    o.append("plantid/admin.py", '''

@admin.register(LeafPhoto)
class LeafPhotoAdmin(admin.ModelAdmin):
    list_display = ["note", "owner", "leaf_shape", "uploaded_at"]
''')
    for name in ("hibiscus", "mango", "money_plant", "neem"):
        add_sample(o, f"samples/{name}_leaf.jpg", getattr(samples, name))

LESSON = lesson(
    title="Leaf photo and simple questions",
    goal="Let a user upload a leaf photo, answer four questions about the leaf and keep both private.",
    outcomes=["Accept photo uploads safely", "Ask questions with a Not sure answer", "Send private photos through a view"],
    analogy="A doctor looks at you and also asks questions. One photo cannot show the size or the smell of a leaf, so our app asks the user too.",
    concepts=[("Pillow", "A Python library that opens, changes and saves pictures."),
              ("Not sure", "An honest empty answer. It is better than a wrong guess."),
              ("Private file", "A file that only its owner can open. A view checks the user first.")],
    code=[("plantid/services/photos.py", "uploaded_file.seek(0)", 6, "Open the photo safely", ["Only JPG, PNG and WEBP are allowed.", "`convert` reads every pixel, so a damaged file is found here.", "Never trust only the file name."]),
          ("plantid/forms.py", "class AnswerForm", 13, "Two forms, one list of questions", ["`LeafForm` gets everything from `AnswerForm` and adds the photo.", "`AnswerForm` alone is used to change the answers later."]),
          ("plantid/views.py", "def leaf_photo", 2, "Send the photo only to its owner", ["The search includes `owner=request.user`.", "The media folder itself is never public."])],
    open="http://127.0.0.1:8000/leaves/upload/",
    build=["Run `pip install Pillow` and add it to `requirements.txt`.", "Set `MEDIA_ROOT` in settings.", "Create the `LeafPhoto` model and migrate.", "Write `services/photos.py`.", "Create both forms, the six views and their URLs.", "Create the three templates.", "Test with the photos in the `samples` folder."],
    expected=["Your leaf photo and your answers are on one page", "A text file renamed to `.jpg` is refused", "Another user gets a 404 for your photo address"],
    mistakes=[("`This field is required` for the photo", "Add `enctype=\"multipart/form-data\"` to the form tag."),
              ("`Cannot use ImageField because Pillow is not installed`", "Run `pip install Pillow` in the virtual environment."),
              ("The photo is a broken picture on the page", "Check the `leaf_photo` URL and that you are logged in.")],
    task=["Create a LeafPhoto model with a photo and four questions.", "Add Not sure to every question.", "Accept only JPG, PNG and WEBP photos up to 4 MB.", "Show the photo only to its owner.", "Let the user change the answers."],
    done=["The sample leaf photo is visible on the page", "Other users cannot open your photo"],
    extra="Show a small picture for each leaf shape next to the question.",
    quiz=[("Where does Django put uploaded files in a request?", "request.FILES"),
          ("Why do we ask for the size of the leaf?", "A photo does not show the real size of a thing."),
          ("Why do we open the photo and not only check its name?", "Anyone can rename a file to .jpg.")])
