"""Shared code writer for the map and reminder projects. Every project folder has its own copy.

Marks such as @app@ and @e@ are replaced by the words of the project (see K.t).
"""
MIGRATE = ["pip install -r requirements.txt", "python manage.py migrate"]
SERVE = MIGRATE + ["python manage.py seed_demo", "python manage.py runserver"]
SHELL = MIGRATE + ["python manage.py shell"]
ADMIN = MIGRATE + ["python manage.py seed_demo", "python manage.py createsuperuser", "python manage.py runserver"]
TESTS = MIGRATE + ["python manage.py test"]


class K:
    """app: app name, e: entity, es: plural, E: model, form: form class, url: list address, brand: site name."""

    def __init__(self, **words):
        self.w = {"T": f"{words['app']}/templates/{words['app']}/", **words}

    def t(self, value):
        if isinstance(value, str):
            for key, word in self.w.items():
                value = value.replace(f"@{key}@", word)
            return value
        if isinstance(value, dict):
            return {k: self.t(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return type(value)(self.t(v) for v in value)
        return value

    def ops(self, o):
        return KOps(o, self.t)


class KOps:
    def __init__(self, o, t):
        self.o, self.t, self.root, self.changed = o, t, o.root, o.changed

    def write(self, p, s): self.o.write(self.t(p), self.t(s))
    def replace(self, p, a, b): self.o.replace(self.t(p), self.t(a), self.t(b))
    def append(self, p, s): self.o.append(self.t(p), self.t(s))
    def run(self, *a): return self.o.run(*[self.t(x) for x in a])
    def migration(self, name): self.run("manage.py", "makemigrations", "@app@", "-n", name)

    def page(self, name, title, body, scripts="", load=""):
        """Writes one template that extends base.html."""
        s = '{% extends "@app@/base.html" %}\n' + (f"{{% load {load} %}}\n" if load else "")
        s += f"\n{{% block title %}}{title} | @brand@{{% endblock %}}\n\n{{% block content %}}\n{body.strip()}\n{{% endblock %}}\n"
        if scripts:
            s += f"\n{{% block scripts %}}\n{scripts.strip()}\n{{% endblock %}}\n"
        self.write(f"@T@{name}.html", s)

    def menu(self, after, name, label):
        self.replace("@T@base.html", f'">{after}</a></li>\n',
                     f'">{after}</a></li>\n          <li class="nav-item"><a class="nav-link" href="{{% url \'{name}\' %}}">{label}</a></li>\n')


# ---------- Part 7 ----------
def list_and_detail(o, heading, card, detail, browse, cols="col-md-6", empty="Nothing found."):
    o.replace("@app@/views.py", "from django.shortcuts import render\n",
              "from django.shortcuts import get_object_or_404, render\n\nfrom .models import @E@\n")
    o.append("@app@/views.py", '''

def @e@_list(request):
    @es@ = @E@.objects.all()
    return render(request, "@app@/@e@_list.html", {"@es@": @es@})


def @e@_detail(request, pk):
    @e@ = get_object_or_404(@E@, pk=pk)
    return render(request, "@app@/@e@_detail.html", {"@e@": @e@})
''')
    o.replace("@app@/urls.py", '''name="about"),
''', '''name="about"),
    path("@url@/", views.@e@_list, name="@e@_list"),
    path("@url@/<int:pk>/", views.@e@_detail, name="@e@_detail"),
''')
    pad = lambda s, n: "\n".join(" " * n + l if l.strip() else l for l in s.strip("\n").splitlines())
    o.page("@e@_list", heading, f'''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">{heading}</h1>
</div>

<div class="row g-3">
  {{% for @e@ in @es@ %}}
  <div class="{cols}">
    <div class="card h-100">
      <div class="card-body">
{pad(card, 8)}
        <a href="{{% url '@e@_detail' @e@.pk %}}">Read more</a>
      </div>
    </div>
  </div>
  {{% empty %}}
  <p>{empty}</p>
  {{% endfor %}}
</div>''')
    o.page("@e@_detail", "{{ @e@ }}", f'''
<a href="{{% url '@e@_list' %}}">Back to the list</a>
<div class="card mt-3">
  <div class="card-body">
{pad(detail, 4)}
  </div>
</div>''')
    o.replace("@T@base.html", '''          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">''', f'''          <li class="nav-item"><a class="nav-link" href="{{% url '@e@_list' %}}">{o.t("@Menu@")}</a></li>
          <li class="nav-item"><a class="nav-link" href="{{% url 'about' %}}">''')
    o.replace("@T@home.html", '''href="{% url 'about' %}">How it works''', f'''href="{{% url '@e@_list' %}}">{browse}''')


# ---------- Part 8 ----------
def add_form(o, form_body, heading, list_heading, after_save=""):
    o.write("@app@/forms.py", '''
from django import forms

from .models import @E@


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxSelectMultiple):
                continue
            css = "form-control"
            if isinstance(field.widget, forms.Select):
                css = "form-select"
            elif isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input d-block"
            field.widget.attrs["class"] = css


class @form@(BootstrapMixin, forms.ModelForm):
''' + form_body.strip("\n") + "\n")
    o.replace("@app@/views.py", '''import get_object_or_404, render

from .models''', '''import get_object_or_404, redirect, render

from .forms import @form@
from .models''')
    o.append("@app@/views.py", f'''

def @e@_create(request):
    form = @form@(request.POST or None)
    if request.method == "POST" and form.is_valid():
        @e@ = form.save()
{after_save}        return redirect("@e@_detail", pk=@e@.pk)
    context = {{"form": form, "heading": "{heading}"}}
    return render(request, "@app@/form.html", context)
''')
    o.replace("@app@/urls.py", '''    path("@url@/<int:pk>/",''', '''    path("@url@/add/", views.@e@_create, name="@e@_create"),
    path("@url@/<int:pk>/",''')
    o.page("form", "{{ heading }}", '''
<div class="row justify-content-center">
  <div class="col-lg-8">
    <h1 class="h3">{{ heading }}</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "@app@/_fields.html" %}
      <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
    </form>
  </div>
</div>''')
    o.write("@T@_fields.html", '''
{% for error in form.non_field_errors %}
  <div class="alert alert-danger">{{ error }}</div>
{% endfor %}
{% for field in form %}
  <div class="mb-3">
    <label class="form-label fw-semibold" for="{{ field.id_for_label }}">{{ field.label }}</label>
    {{ field }}
    {% if field.help_text %}<div class="form-text">{{ field.help_text|safe }}</div>{% endif %}
    {% for error in field.errors %}
      <div class="text-danger small">{{ error }}</div>
    {% endfor %}
  </div>
{% endfor %}
''')
    o.replace("@T@@e@_list.html", f'''{list_heading}</h1>
''', f'''{list_heading}</h1>
  <a class="btn btn-brand" href="{{% url '@e@_create' %}}">{heading}</a>
''')


# ---------- Part 9 ----------
def edit_and_delete(o, clean, word, after_save=""):
    o.append("@app@/forms.py", "\n" + clean.strip("\n") + "\n")
    o.replace("@app@/views.py", "from django.shortcuts", "from django.contrib import messages\nfrom django.shortcuts")
    o.replace("@app@/views.py", '''        return redirect("@e@_detail", pk=@e@.pk)
''', f'''        messages.success(request, "{word} added.")
        return redirect("@e@_detail", pk=@e@.pk)
''')
    o.append("@app@/views.py", f'''

def @e@_update(request, pk):
    @e@ = get_object_or_404(@E@, pk=pk)
    form = @form@(request.POST or None, instance=@e@)
    if request.method == "POST" and form.is_valid():
        form.save()
{after_save}        messages.success(request, "{word} updated.")
        return redirect("@e@_detail", pk=@e@.pk)
    context = {{"form": form, "heading": "Edit {word.lower()}"}}
    return render(request, "@app@/form.html", context)


def @e@_delete(request, pk):
    @e@ = get_object_or_404(@E@, pk=pk)
    if request.method == "POST":
        @e@.delete()
        messages.success(request, "{word} deleted.")
        return redirect("@e@_list")
    return render(request, "@app@/confirm_delete.html", {{"object": @e@}})
''')
    o.replace("@app@/urls.py", '''name="@e@_detail"),
''', '''name="@e@_detail"),
    path("@url@/<int:pk>/edit/", views.@e@_update, name="@e@_update"),
    path("@url@/<int:pk>/delete/", views.@e@_delete, name="@e@_delete"),
''')
    o.page("confirm_delete", "Delete", '''
<h1 class="h3">Delete "{{ object }}"?</h1>
<p>This cannot be undone.</p>
<form method="post">
  {% csrf_token %}
  <button class="btn btn-danger" type="submit">Yes, delete</button>
  <a class="btn btn-outline-secondary" href="{% url 'home' %}">Cancel</a>
</form>''')
    o.replace("@T@@e@_detail.html", '''  </div>
</div>
{% endblock %}''', '''    <a class="btn btn-outline-secondary btn-sm" href="{% url '@e@_update' @e@.pk %}">Edit</a>
    <a class="btn btn-outline-danger btn-sm" href="{% url '@e@_delete' @e@.pk %}">Delete</a>
  </div>
</div>
{% endblock %}''')
    o.replace("@T@base.html", '''    {% block content %}''', '''    {% for message in messages %}
      <div class="alert alert-{% if message.tags == 'error' %}danger{% else %}{{ message.tags }}{% endif %}">{{ message }}</div>
    {% endfor %}
    {% block content %}''')


# ---------- Part 11 ----------
def owner(o, private, sample_help, related, badge_before, mine="Mine"):
    """private: other users cannot see the row. Otherwise everyone can see it, but only the owner can change it."""
    M, V = "@app@/models.py", "@app@/views.py"
    if private:
        o.replace(M, "from django.db import models\n", "from django.conf import settings\nfrom django.db import models\nfrom django.db.models import Q\n")
        o.replace(M, "class @E@(models.Model):\n", '''class @E@QuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample @es@ (no owner) plus the user's own @es@."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class @E@(models.Model):
''')
    else:
        o.replace(M, "from django.db import models\n", "from django.conf import settings\nfrom django.db import models\n")
    o.replace(M, "class @E@(models.Model):\n", f'''class @E@(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="{related}",
        help_text="{sample_help}",
    )
''')
    if private:
        text = (o.root / o.t(M)).read_text()
        cls = text.index(o.t("class @E@(models.Model)"))
        meta = text.index("\n    class Meta:", cls)
        (o.root / o.t(M)).write_text(text[:meta] + o.t("\n    objects = @E@QuerySet.as_manager()\n") + text[meta:])
        o.replace(V, "@E@.objects.all()", "@E@.objects.visible_to(request.user)")
        o.replace(V, '''def @e@_detail(request, pk):
    @e@ = get_object_or_404(@E@, pk=pk)''', '''def @e@_detail(request, pk):
    @e@ = get_object_or_404(@E@.objects.visible_to(request.user), pk=pk)''')
    o.migration(o.t("@e@_owner"))
    for v in ("update", "delete"):
        o.replace(V, f"def @e@_{v}(request, pk):\n    @e@ = get_object_or_404(@E@, pk=pk)", f"def @e@_{v}(request, pk):\n    @e@ = get_object_or_404(@E@, pk=pk, owner=request.user)")
    o.replace(V, "        @e@ = form.save()\n", "        @e@ = form.save(commit=False)\n        @e@.owner = request.user\n        @e@.save()\n")
    o.replace("@T@@e@_detail.html", "{% if user.is_authenticated %}", "{% if @e@.owner == user %}")
    o.replace("@T@@e@_list.html", badge_before, f'''<span class="badge {{% if @e@.owner == user %}}text-bg-success{{% else %}}text-bg-secondary{{% endif %}} float-end">
          {{% if @e@.owner == user %}}{mine}{{% elif not @e@.owner %}}Sample{{% else %}}Member{{% endif %}}
        </span>
        {badge_before}''' if not private else f'''<span class="badge {{% if @e@.owner %}}text-bg-success{{% else %}}text-bg-secondary{{% endif %}} float-end">
          {{% if @e@.owner %}}{mine}{{% else %}}Sample{{% endif %}}
        </span>
        {badge_before}''')


# ---------- Maps ----------
MAP_JS = '''
// Draws the map described by the JSON in "map-data". Any page can use this file.
const mapData = JSON.parse(document.getElementById("map-data").textContent);
const mapBox = document.getElementById("map");

function makePin(marker) {
  const pin = document.createElement("div");
  pin.className = "pin " + (marker.kind || "");
  pin.textContent = marker.label || "";
  return L.divIcon({ html: pin, className: "", iconSize: [30, 30] });
}

function makePopup(marker) {
  // textContent shows user text as plain text, so nobody can add a script here.
  const popup = document.createElement("div");
  const title = document.createElement("strong");
  title.textContent = marker.title;
  popup.append(title, document.createElement("br"), marker.text || "");
  return popup;
}

function drawMap() {
  const map = L.map(mapBox).setView(mapData.center, mapData.zoom || 12);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
  }).addTo(map);
  const points = mapData.markers.map((marker) => {
    const point = [marker.lat, marker.lng];
    const pin = L.marker(point, { icon: makePin(marker), title: marker.title });
    pin.bindPopup(makePopup(marker)).addTo(map);
    return point;
  });
  if (mapData.line) L.polyline(points, { color: "#334155", weight: 3 }).addTo(map);
  if (points.length > 1) map.fitBounds(points, { padding: [30, 30], maxZoom: 14 });
  return map;
}

function allowPicking(map) {
  // A click on the map fills the latitude and longitude boxes of the form.
  const latBox = document.getElementById(mapData.pick[0]);
  const lngBox = document.getElementById(mapData.pick[1]);
  let pin = null;
  function choose(lat, lng) {
    latBox.value = lat.toFixed(4);
    lngBox.value = lng.toFixed(4);
    if (pin) pin.remove();
    pin = L.marker([lat, lng], { icon: makePin({ kind: "me", label: "You" }) }).addTo(map);
  }
  if (latBox.value && lngBox.value) choose(Number(latBox.value), Number(lngBox.value));
  map.on("click", (event) => choose(event.latlng.lat, event.latlng.lng));
  const button = document.getElementById("use-my-location");
  if (button) button.addEventListener("click", () => {
    navigator.geolocation.getCurrentPosition(
      (place) => { choose(place.coords.latitude, place.coords.longitude); map.panTo([place.coords.latitude, place.coords.longitude]); },
      () => { button.textContent = "Location not allowed. Click the map."; },
    );
  });
}

if (window.L) {
  const map = drawMap();
  if (mapData.pick) allowPicking(map);
} else {
  mapBox.textContent = "The map could not load. Please use the list on this page.";
}
'''


def add_map(o):
    o.append("config/settings.py", '''
# OpenStreetMap needs to know which website is asking for its map pictures.
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
''')
    o.write("@app@/static/@app@/map.js", MAP_JS)
    o.write("@T@_map.html", '''
{% load static %}
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css">
<div id="map" class="map-box" role="region" aria-label="Map. The same places are listed on this page."></div>
{{ map_data|json_script:"map-data" }}
<script defer src="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js"></script>
<script defer src="{% static '@app@/map.js' %}"></script>
''')
    o.append("@app@/static/@app@/style.css", '''
.map-box { height: 340px; border-radius: .75rem; border: 1px solid #cbd5e1; background: #e2e8f0; z-index: 0; }

.pin {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  border: 2px solid white;
  background: var(--brand);
  color: white;
  font: bold 12px/26px sans-serif;
  text-align: center;
  box-shadow: 0 1px 4px rgb(0 0 0 / 40%);
}
.pin.me { background: #0f172a; font-size: 10px; }
.pin.soft { background: #475569; }
''')


DISTANCE = '''
"""Distance between two points on the Earth."""
from math import asin, cos, radians, sin, sqrt

EARTH_RADIUS_KM = 6371


def distance_km(lat1, lng1, lat2, lng2):
    """The haversine formula: straight-line distance on a round Earth."""
    lat1, lng1, lat2, lng2 = map(radians, (lat1, lng1, lat2, lng2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))
'''


# ---------- Part 14 ----------
def env(o):
    """Reads settings from a .env file."""
    o.append("requirements.txt", "python-dotenv>=1.0\nrequests>=2.32\n")
    o.write(".env.example", '''
# Copy this file to .env and add your key. Never upload .env to GitHub.
# Leave the key empty to use demo mode.
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
''')
    o.replace("config/settings.py", "from pathlib import Path\n", "import os\nfrom pathlib import Path\n\nfrom dotenv import load_dotenv\n")
    o.replace("config/settings.py", "BASE_DIR = Path(__file__).resolve().parent.parent\n", "BASE_DIR = Path(__file__).resolve().parent.parent\nload_dotenv(BASE_DIR / '.env')\n")
    o.append("config/settings.py", '''
# AI settings. Without a key the app uses demo mode.
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')
''')


def gemini(o, doc, first, demo):
    """first: the public function and build_prompt. demo: the function used without a key."""
    env(o)
    o.write("@app@/services/ai.py", f'''
"""{doc}"""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


{first.strip()}


def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={{"x-goog-api-key": settings.GEMINI_API_KEY}},
        json={{"model": settings.GEMINI_MODEL, "input": prompt, "store": False}},
        timeout=30,
    )
    response.raise_for_status()
    return read_answer(response.json())


def read_answer(data):
    parts = [
        content.get("text", "")
        for step in data.get("steps", []) if step.get("type") == "model_output"
        for content in step.get("content", []) if content.get("type") == "text"
    ]
    text = "".join(parts).strip()
    if not text:
        raise ValueError("Gemini returned no text")
    return text


{demo.strip()}
''')


SOURCE = '''<span class="badge text-bg-light border">{% if @v@ == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}</span>'''


# ---------- Part 16 ----------
def pagination(o):
    o.write("@T@_pagination.html", '''
{% if page.paginator.num_pages > 1 %}
<nav class="mt-4" aria-label="Pages">
  <ul class="pagination">
    {% for number in page.paginator.page_range %}
    <li class="page-item {% if number == page.number %}active{% endif %}">
      <a class="page-link" href="{% querystring page=number %}">{{ number }}</a>
    </li>
    {% endfor %}
  </ul>
</nav>
{% endif %}
''')
    o.replace("@app@/views.py", "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.shortcuts")
    o.replace("@T@@e@_list.html", "in @es@ %}", "in page %}")
    o.replace("@T@@e@_list.html", '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "@app@/_pagination.html" %}
{% endblock %}''')


# ---------- Part 17 ----------
def charts_js(calls):
    return '''
const BRAND = getComputedStyle(document.documentElement).getPropertyValue("--brand").trim();

function readData(id) {
  const element = document.getElementById(id);
  return element ? JSON.parse(element.textContent) : null;
}

function drawChart(canvasId, dataId, type, options) {
  const data = readData(dataId);
  if (!data) return;
  new Chart(document.getElementById(canvasId), {
    type: type,
    data: {
      labels: data.labels,
      datasets: [{ data: data.values, borderColor: BRAND, backgroundColor: BRAND }],
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      ...options,
    },
  });
}

''' + calls.strip() + "\n"


def dashboard(o, stats, numbers, charts, js, empty, has="stats.count"):
    """numbers: [(label, value)], charts: [(canvas id, stats key, heading, description)]"""
    o.write("@app@/services/stats.py", stats)
    o.append("@app@/views.py", '''

@login_required
def dashboard(request):
    return render(request, "@app@/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.replace("@app@/urls.py", '''    path("@url@/", views''', '''    path("dashboard/", views.dashboard, name="dashboard"),
    path("@url@/", views''')
    n = "".join(f'''  <div class="col-md-{12 // len(numbers)}"><div class="card card-body">
    <span class="text-secondary">{a}</span><strong class="fs-2">{b}</strong></div></div>
''' for a, b in numbers)
    c = "".join(f'''  <div class="col-lg-6"><div class="card card-body">
    <h2 class="h6">{h}</h2>
    <div class="chart-box"><canvas id="{i}-chart" role="img" aria-label="{d}"></canvas></div>
  </div></div>
''' for i, _, h, d in charts)
    data = "".join(f'{{{{ stats.{key}|json_script:"{i}-data" }}}}\n' for i, key, _, _ in charts)
    o.page("dashboard", "Dashboard", f'''
<h1 class="h3">Dashboard</h1>
<div class="row g-3 mb-3">
{n}</div>

{{% if {has} %}}
<div class="row g-3">
{c}</div>
{data}{{% else %}}
{empty}
{{% endif %}}''', '''<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.js"></script>
<script src="{% static '@app@/dashboard.js' %}"></script>''', load="static")
    o.write("@app@/static/@app@/dashboard.js", charts_js(js))
    o.append("@app@/static/@app@/style.css", "\n.chart-box { position: relative; height: 260px; }\n")


# ---------- Part 18 ----------
def api(o, serializers, views, routes):
    o.append("requirements.txt", "djangorestframework>=3.16\n")
    o.replace("config/settings.py", "    '@app@',\n", "    'rest_framework',\n    '@app@',\n")
    o.append("config/settings.py", '''
# REST API settings
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_THROTTLE_CLASSES': ['rest_framework.throttling.UserRateThrottle'],
    'DEFAULT_THROTTLE_RATES': {'user': '60/min'},
}
''')
    o.write("@app@/api/__init__.py", "")
    o.write("@app@/api/serializers.py", serializers)
    o.write("@app@/api/views.py", views)
    o.write("@app@/api/urls.py", '''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
''' + "".join(f'router.register("{u}", views.{v}, basename="api-{u}")\n' for u, v in routes) + '''
urlpatterns = router.urls
''')
    o.replace("config/urls.py", '''    path("accounts/",''', '''    path("api/", include("@app@.api.urls")),
    path("accounts/",''')


# ---------- Part 19 ----------
def error_pages(o):
    o.write("@app@/templates/404.html", '''
{% extends "@app@/base.html" %}

{% block title %}Page not found{% endblock %}

{% block content %}
<div class="text-center py-5">
  <h1>Page not found</h1>
  <p>This page does not exist, or you do not have permission to see it.</p>
  <a class="btn btn-brand" href="{% url 'home' %}">Go to home page</a>
</div>
{% endblock %}
''')
    o.write("@app@/templates/500.html", '''
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Something went wrong</title></head>
<body style="font-family: sans-serif; text-align: center; padding: 4rem">
  <h1>Something went wrong</h1>
  <p>Please try again after a few minutes.</p>
  <a href="/">Go to home page</a>
</body>
</html>
''')


# ---------- Lessons that follow the same steps in every project ----------
def lesson7(**x):
    return {**dict(
        title="List and detail pages",
        goal="Read @es@ from the database and show them on a list page and a detail page.",
        outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
        concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
                  ("Primary key (pk)", "A unique number for every row."),
                  ("404", "The web's answer for `this page does not exist`.")],
        run=SERVE, open="http://127.0.0.1:8000/@url@/",
        build=["Write `@e@_list` and `@e@_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `@e@_list.html` and `@e@_detail.html`.", "Add a @Menu@ link to the menu."],
        mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
                  ("`NoReverseMatch`", "Pass the row number: `{% url '@e@_detail' @e@.pk %}`."),
                  ("`@e@_detail() got an unexpected keyword`", "The name in `<int:pk>` and in the function must match.")],
        task=["Create a page that lists all @es@ from the database.", "Create a detail page for one @e@.", "Show a 404 when the @e@ does not exist.", "Add a @Menu@ link to the menu."],
        done=["All sample @es@ are visible", "/@url@/999/ shows a 404 page"],
        extra="Show the total number of @es@ beside the heading.",
        quiz=[("What does objects.all() return?", "A QuerySet with every row."),
              ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
              ("When is {% empty %} used?", "When the list in a for loop has no items.")]), **x}


def lesson8(**x):
    return {**dict(
        outcomes=["Create a ModelForm", "Handle GET and POST in one view", "Protect a form with a CSRF token"],
        concepts=[("ModelForm", "A form that Django builds from a model."),
                  ("GET and POST", "GET asks to see a page. POST sends data to be saved."),
                  ("CSRF token", "A secret value that proves the form came from your own website.")],
        run=SERVE, open="http://127.0.0.1:8000/@url@/add/",
        build=["Create `@app@/forms.py` with `@form@`.", "Write the `@e@_create` view.", "Add `@url@/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add a button on the list page."],
        mistakes=[("`CSRF verification failed`", "Add `{% csrf_token %}` inside the form tag."),
                  ("Nothing is saved", "Check that the form has `method=\"post\"`."),
                  ("Form has no style", "Check that `BootstrapMixin` is written before `forms.ModelForm`.")],
        quiz=[("Which method is used to send form data for saving?", "POST"),
              ("What does is_valid() do?", "It checks all fields and collects the errors."),
              ("Why redirect after saving?", "So a page refresh does not send the form again.")]), **x}


def lesson9(**x):
    return {**dict(
        title="Edit, delete and validation",
        outcomes=["Edit a saved row", "Delete safely with a confirm page", "Write your own validation rule"],
        concepts=[("CRUD", "Create, Read, Update, Delete: the four basic actions on data."),
                  ("Validation", "Checking data before it is saved."),
                  ("Messages", "One-time notes such as `Saved` shown on the next page.")],
        run=SERVE, open="http://127.0.0.1:8000/@url@/",
        quiz=[("What does CRUD mean?", "Create, Read, Update, Delete."),
              ("What does instance= do in a form?", "It connects the form to an existing row."),
              ("Why delete only with POST?", "So a simple link or a web crawler cannot delete data.")]), **x}


def lesson18(**x):
    return {**dict(
        title="Build a REST API",
        goal="Offer the same features as JSON, so a mobile app or another website can use them.",
        outcomes=["Create serializers", "Create API views with viewsets", "Test the API in the browser"],
        concepts=[("REST API", "Web addresses that send and receive data as JSON, not HTML."),
                  ("Serializer", "Changes a Python object into JSON and checks incoming data."),
                  ("ViewSet", "One class that gives list, detail, create and delete.")],
        run=SERVE, open="http://127.0.0.1:8000/api/ (login first)",
        build=["Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.", "Create the folder `@app@/api/`.", "Write serializers, views and URLs.", "Include the API in `config/urls.py`.", "Log in and open `/api/`."],
        extra="Add token login, so the API can be tested from Postman."), **x}


def lesson19(tests, **x):
    return {**dict(
        title="Testing and error pages",
        goal="Write automatic tests for the main features and add friendly error pages.",
        outcomes=["Write tests for logic and pages", "Test security rules", "Create 404 and 500 pages"],
        concepts=[("Unit test", "Checks one small function."),
                  ("Test client", "A pretend browser that opens pages inside a test."),
                  ("Mock", "A fake replacement, so tests never call the real Gemini API.")],
        run=TESTS,
        expected=[f"The terminal shows `Ran {tests} tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
        mistakes=[("`Found 0 test(s)`", "Test names must start with `test_`."),
                  ("Tests call the real AI", "Use `patch` or set the key to empty in the test."),
                  ("My 404 page is not showing", "Django shows it only when `DEBUG = False`.")],
        quiz=[("Which command runs the tests?", "python manage.py test"),
              ("Do tests change your real database?", "No, Django creates a temporary one."),
              ("Why do we mock the AI?", "Tests must be fast, free and work without internet.")]), **x}


# ---------- Tests used by every AI project ----------
def ai_tests(call, demo_word):
    return f'''
@override_settings(GEMINI_API_KEY="")
class AiTests(SimpleTestCase):
    def test_demo_mode_without_key(self):
        text, source = {call}
        self.assertEqual(source, "demo")
        self.assertIn("{demo_word}", text)

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("@app@.services.ai.requests.post")
    def test_gemini_answer_is_read(self, post):
        post.return_value.json.return_value = {{"steps": [
            {{"type": "model_output", "content": [{{"type": "text", "text": "Hello from AI"}}]}}
        ]}}
        self.assertEqual({call}, ("Hello from AI", "gemini"))

    @override_settings(GEMINI_API_KEY="test-key")
    @patch("@app@.services.ai.requests.post", side_effect=requests.ConnectionError)
    def test_no_internet_uses_demo(self, post):
        with self.assertLogs("@app@.services.ai", "WARNING"):
            self.assertEqual({call}[1], "demo")
'''


# ---------- Public demo only: keep the sample dates fresh ----------
def fresh_dates(fields):
    """Called from demo_seed.py inside the demo folder. fields: ["app.Model.field", ...]
    The demo database is made once. When the host starts later, all dates move forward by the same number of days."""
    from datetime import date
    from pathlib import Path
    Path("config/demo_dates.py").write_text(f'''"""Public demo only: moves the sample dates forward, so they always look current."""
from datetime import date, timedelta

from django.apps import apps
from django.conf import settings
from django.db.models import DateTimeField, ExpressionWrapper, F

MADE_ON = {date.today().isoformat()!r}
FIELDS = {fields!r}


def refresh():
    marker = settings.TMP / "demo-dates.txt"
    last = date.fromisoformat(marker.read_text() if marker.exists() else MADE_ON)
    move = timedelta(days=(date.today() - last).days)
    if move.days <= 0:
        return
    for path in FIELDS:
        app, model, name = path.split(".")
        table = apps.get_model(app, model)
        if isinstance(table._meta.get_field(name), DateTimeField):
            value = ExpressionWrapper(F(name) + move, output_field=DateTimeField())
            table.objects.exclude(**{{name: None}}).update(**{{name: value}})
        else:
            for row in table.objects.exclude(**{{name: None}}):
                table.objects.filter(pk=row.pk).update(**{{name: getattr(row, name) + move}})
    marker.write_text(date.today().isoformat())
''')
    wsgi = Path("config/wsgi.py")
    wsgi.write_text(wsgi.read_text() + "\nfrom config.demo_dates import refresh  # public demo only\n\nrefresh()\n")
