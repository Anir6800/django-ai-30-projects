from common import lesson, nav
from text import P

T = "plantid/templates/plantid/"

def code(o):
    V = "plantid/views.py"
    o.replace(V, "from django.shortcuts import render\n", "from django.shortcuts import get_object_or_404, render\n\nfrom .models import Plant\n")
    o.append(V, '''

def plant_list(request):
    plants = Plant.objects.select_related("plant_type")
    return render(request, "plantid/plant_list.html", {"plants": plants})


def plant_detail(request, pk):
    plant = get_object_or_404(Plant, pk=pk)
    return render(request, "plantid/plant_detail.html", {"plant": plant})
''')
    o.replace("plantid/urls.py", '''name="about"),
''', '''name="about"),
    path("plants/", views.plant_list, name="plant_list"),
    path("plants/<int:pk>/", views.plant_detail, name="plant_detail"),
''')
    o.write(T + "plant_list.html", '''
{% extends "plantid/base.html" %}

{% block title %}Plants | Leaf Finder{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Plants</h1>
</div>

<div class="row g-3">
  {% for plant in plants %}
  <div class="col-md-6 col-lg-4">
    <div class="card h-100">
      <div class="card-body">
        <span class="badge text-bg-light border">{{ plant.plant_type }}</span>
        <h2 class="h5 mt-2 mb-1">{{ plant.name }}</h2>
        <p class="text-secondary mb-2">{{ plant.local_name }}</p>
        <p class="mb-2">Leaf: {{ plant.get_leaf_shape_display }}</p>
        <a href="{% url 'plant_detail' plant.pk %}">Leaf and care tips</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No plants found.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "_safety_note.html", '''
<p class="alert alert-warning small mb-0 mt-3">
  Never eat a plant, or use it as medicine, because of this app. The result can be wrong,
  and some common plants are harmful. Ask a person who knows plants well.
</p>
''')
    o.write(T + "plant_detail.html", '''
{% extends "plantid/base.html" %}

{% block title %}{{ plant.name }} | Leaf Finder{% endblock %}

{% block content %}
<a href="{% url 'plant_list' %}">Back to plants</a>
<div class="card mt-3">
  <div class="card-body">
    <span class="badge text-bg-light border">{{ plant.plant_type }}</span>
    <h1 class="h3 mt-2">{{ plant }}</h1>
    <h2 class="h6">The leaf</h2>
    <ul>
      <li>Shape: {{ plant.get_leaf_shape_display }}</li>
      <li>Edge: {{ plant.get_leaf_edge_display }}</li>
      <li>Size: {{ plant.get_leaf_size_display }}</li>
      <li>Smell: {{ plant.get_leaf_smell_display }}</li>
      <li>Colour: {{ plant.get_leaf_colour_display }}</li>
    </ul>
    <h2 class="h6">Care</h2>
    {{ plant.care|linebreaks }}
  </div>
</div>
{% include "plantid/_safety_note.html" %}
{% endblock %}
''')
    nav(o, P, "Plants", "plant_list", login=False)
    o.replace(T + "home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url 'plant_list' %}">Browse plants''')

LESSON = lesson(
    title="List and detail pages",
    goal="Read plants from the database and show them on a list page and a detail page.",
    outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
              ("Primary key (pk)", "A unique number for every row."),
              ("404", "The web's answer for `this page does not exist`.")],
    code=[("plantid/views.py", "def plant_list", 8, "Two database views", ["`select_related` reads each plant and its type in one query.", "`get_object_or_404` finds one plant or shows a 404."]),
          ("plantid/templates/plantid/plant_detail.html", "    <ul>", 7, "Show the text, not the code", ["The database has `heart`. `get_leaf_shape_display` shows Heart.", "Django makes this method for every field with choices."]),
          ("plantid/templates/plantid/_safety_note.html", "<p class", 4, "A safety note", ["The note is one small file, so all pages show the same text.", "Eating the wrong plant can be dangerous."])],
    open="http://127.0.0.1:8000/plants/",
    build=["Write `plant_list` and `plant_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create the list and detail templates.", "Add the note from `_safety_note.html`.", "Add a Plants link to the menu."],
    expected=["`/plants/` shows 15 plant cards", "Each card has the plant type and leaf shape", "`/plants/999/` shows Page not found"],
    mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
              ("`NoReverseMatch`", "Pass the number: `{% url 'plant_detail' plant.pk %}`."),
              ("`TemplateDoesNotExist`", "Check the folder `templates/plantid/` and the file name.")],
    task=["Create a page that lists all plants from the database.", "Create a detail page with the leaf facts and care tips.", "Add a clear safety note.", "Show a 404 when the plant does not exist."],
    done=["All sample plants are visible", "/plants/999/ shows a 404 page"],
    extra="Group the list by plant type with the {% regroup %} tag.",
    quiz=[("What does select_related do?", "It reads the linked plant type in the same query, so the page is faster."),
          ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
          ("Why do we show a safety note?", "The app can be wrong, and some plants are harmful.")])
