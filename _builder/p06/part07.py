from common import lesson, nav
from text import P

T = "plantcare/templates/plantcare/"

def code(o):
    V = "plantcare/views.py"
    o.replace(V, "from django.shortcuts import render\n", "from django.shortcuts import get_object_or_404, render\n\nfrom .models import Disease\n")
    o.append(V, '''

def disease_list(request):
    diseases = Disease.objects.select_related("crop")
    return render(request, "plantcare/disease_list.html", {"diseases": diseases})


def disease_detail(request, pk):
    disease = get_object_or_404(Disease, pk=pk)
    return render(request, "plantcare/disease_detail.html", {"disease": disease})
''')
    o.replace("plantcare/urls.py", '''name="about"),
''', '''name="about"),
    path("diseases/", views.disease_list, name="disease_list"),
    path("diseases/<int:pk>/", views.disease_detail, name="disease_detail"),
''')
    o.write(T + "_sign.html", '''
<span class="badge {% if sign == 'brown' %}sign-brown{% elif sign == 'yellow' %}text-bg-warning{% elif sign == 'white' %}text-bg-light border{% elif sign == 'none' %}text-bg-success{% else %}text-bg-secondary{% endif %}">
  {{ label }}
</span>
''')
    o.append("plantcare/static/plantcare/style.css", "\n.sign-brown { background: #78350f; color: white; }\n")
    o.write(T + "disease_list.html", '''
{% extends "plantcare/base.html" %}

{% block title %}Diseases | Plant Doctor{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Plant diseases</h1>
</div>

<div class="row g-3">
  {% for disease in diseases %}
  <div class="col-md-6 col-lg-4">
    <div class="card h-100">
      <div class="card-body">
        {% include "plantcare/_sign.html" with sign=disease.main_sign label=disease.get_main_sign_display %}
        <h2 class="h5 mt-2 mb-1">{{ disease.name }}</h2>
        <p class="text-secondary mb-2">{{ disease.crop }}{% if disease.crop.local_name %} ({{ disease.crop.local_name }}){% endif %}</p>
        <p>{{ disease.signs|truncatewords:12 }}</p>
        <a href="{% url 'disease_detail' disease.pk %}">Read more</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No diseases found.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "_expert_note.html", '''
<p class="alert alert-warning small mb-0 mt-3">
  This is general information, not an expert's advice. Before you use any chemical,
  ask your local agriculture office
  or call the Kisan Call Centre: 1800-180-1551 (free in India).
</p>
''')
    o.write(T + "disease_detail.html", '''
{% extends "plantcare/base.html" %}

{% block title %}{{ disease.name }} | Plant Doctor{% endblock %}

{% block content %}
<a href="{% url 'disease_list' %}">Back to diseases</a>
<div class="card mt-3">
  <div class="card-body">
    {% include "plantcare/_sign.html" with sign=disease.main_sign label=disease.get_main_sign_display %}
    <h1 class="h3 mt-2">{{ disease.name }}</h1>
    <p class="text-secondary">Crop: {{ disease.crop }}</p>
    <h2 class="h6">How it looks</h2>
    {{ disease.signs|linebreaks }}
    <h2 class="h6">Safe first steps</h2>
    {{ disease.care|linebreaks }}
  </div>
</div>
{% include "plantcare/_expert_note.html" %}
{% endblock %}
''')
    nav(o, P, "Diseases", "disease_list", login=False)
    o.replace(T + "home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url 'disease_list' %}">Browse diseases''')

LESSON = lesson(
    title="List and detail pages",
    goal="Read diseases from the database and show them on a list page and a detail page.",
    outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
              ("Primary key (pk)", "A unique number for every row."),
              ("404", "The web's answer for `this page does not exist`.")],
    code=[("plantcare/views.py", "def disease_list", 8, "Two database views", ["`select_related` reads each disease and its crop in one query.", "`get_object_or_404` finds one disease or shows a 404."]),
          ("plantcare/urls.py", 'path("diseases/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("plantcare/templates/plantcare/_expert_note.html", "<p class", 5, "An honest note on every result", ["The note is one small file, so all pages show the same text.", "A wrong treatment can harm a crop, so we send people to an expert."])],
    open="http://127.0.0.1:8000/diseases/",
    build=["Write `disease_list` and `disease_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `_sign.html` for the coloured badge.", "Create the list and detail templates.", "Add the note from `_expert_note.html`.", "Add a Diseases link to the menu."],
    expected=["`/diseases/` shows 15 disease cards", "Each card has a badge with the main sign", "`/diseases/999/` shows Page not found"],
    mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
              ("`NoReverseMatch`", "Pass the number: `{% url 'disease_detail' disease.pk %}`."),
              ("The badge has no text", "Pass the label: `with sign=... label=...` in the include tag.")],
    task=["Create a page that lists all diseases from the database.", "Create a detail page with signs and first steps.", "Add a clear note to ask an expert.", "Show a 404 when the disease does not exist."],
    done=["All sample diseases are visible", "/diseases/999/ shows a 404 page"],
    extra="Group the list by crop with the {% regroup %} tag.",
    quiz=[("What does select_related do?", "It reads the linked crop in the same query, so the page is faster."),
          ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
          ("Why do we show a note about experts?", "The app gives general information and can be wrong.")])
