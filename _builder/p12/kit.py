"""Small building blocks used by the lesson files of this project (code that is the same idea in every CRUD site)."""
RUN = ["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"]
HOST = "http://127.0.0.1:8000"


class Kit:
    """$app, $brand, $ent, $Model, $Form, $url, $label, $labels are replaced in every text."""
    def __init__(self, **names):
        self.n = names
        self.app = names["app"]
        self.T = f"{self.app}/templates/{self.app}/"
        self.V, self.M, self.F, self.U = (f"{self.app}/{x}.py" for x in ("views", "models", "forms", "urls"))
        self.S = f"{self.app}/services/"
        self.SEED = f"{self.app}/management/commands/seed_demo.py"

    def x(self, value):
        if isinstance(value, str):
            for k in sorted(self.n, key=len, reverse=True):
                value = value.replace("$" + k, self.n[k])
            return value
        if isinstance(value, dict): return {k: self.x(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)): return type(value)(self.x(v) for v in value)
        return value

    # ---- file helpers ----
    def write(self, o, path, text): o.write(self.x(path), self.x(text))
    def append(self, o, path, text): o.append(self.x(path), self.x(text))
    def replace(self, o, path, a, b): o.replace(self.x(path), self.x(a), self.x(b))

    def page(self, o, name, title, body, scripts="", load=""):
        text = '{% extends "$app/base.html" %}\n' + (f"{{% load {load} %}}\n" if load else "")
        text += f"\n{{% block title %}}{title} | $brand{{% endblock %}}\n\n{{% block content %}}\n{body.strip(chr(10))}\n{{% endblock %}}\n"
        if scripts: text += f"\n{{% block scripts %}}\n{scripts.strip(chr(10))}\n{{% endblock %}}\n"
        self.write(o, self.T + name, text)

    def nav(self, o, after, url, label, start=False):
        """Adds a menu link after another one. start=True opens the 'logged in' group."""
        link = f'''          <li class="nav-item"><a class="nav-link" href="{{% url '{url}' %}}">{label}</a></li>\n'''
        if start: link = "          {% if user.is_authenticated %}\n" + link + "          {% endif %}\n"
        self.replace(o, self.T + "base.html", f'">{after}</a></li>\n', f'">{after}</a></li>\n' + link)

    def url(self, o, after, lines):
        self.replace(o, self.U, f'name="{after}"),\n', f'name="{after}"),\n' + lines.lstrip("\n"))

    # ---- parts 7, 8, 9 and 11: list, detail, forms, owner ----
    def views7(self, o, order="objects.all()"):
        self.replace(o, self.V, "from django.shortcuts import render\n", "from django.shortcuts import get_object_or_404, render\n\nfrom .models import $Model\n")
        self.append(o, self.V, '''

def $ent_list(request):
    $ents = $Model.objects.all()
    return render(request, "$app/$ent_list.html", {"$ents": $ents})


def $ent_detail(request, pk):
    $ent = get_object_or_404($Model, pk=pk)
    return render(request, "$app/$ent_detail.html", {"$ent": $ent})
''')
        self.url(o, "about", '''
    path("$url/", views.$ent_list, name="$ent_list"),
    path("$url/<int:pk>/", views.$ent_detail, name="$ent_detail"),
''')
        self.replace(o, self.T + "base.html", '''          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">''', '''          <li class="nav-item"><a class="nav-link" href="{% url '$ent_list' %}">$Menu</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">''')
        self.replace(o, self.T + "home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url '$ent_list' %}">$browse''')

    def form8(self, o, meta, m2m=False):
        self.write(o, self.F, '''
from django import forms

from .models import $Model


class BootstrapMixin:
    """Adds CSS classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, (forms.CheckboxSelectMultiple, forms.RadioSelect)):
                css = "choice-list"
            elif isinstance(widget, forms.CheckboxInput):
                css = "form-check-input d-block"
            elif isinstance(widget, forms.Select):
                css = "form-select"
            else:
                css = "form-control"
            widget.attrs["class"] = css


class $Form(BootstrapMixin, forms.ModelForm):
    class Meta:
''' + "".join(f"        {l}\n" if l else "\n" for l in meta.strip("\n").splitlines()))
        self.replace(o, self.V, "import get_object_or_404, render\n\nfrom .models", "import get_object_or_404, redirect, render\n\nfrom .forms import $Form\nfrom .models")
        self.append(o, self.V, '''

def $ent_create(request):
    form = $Form(request.POST or None)
    if request.method == "POST" and form.is_valid():
        $ent = form.save()
        return redirect("$ent_detail", pk=$ent.pk)
    context = {"form": form, "heading": "Add $a_label"}
    return render(request, "$app/form.html", context)
''')
        self.replace(o, self.U, '    path("$url/<int:pk>/",', '    path("$url/add/", views.$ent_create, name="$ent_create"),\n    path("$url/<int:pk>/",')
        self.page(o, "form.html", "{{ heading }}", '''
<div class="row justify-content-center">
  <div class="col-lg-8">
    <h1 class="h3">{{ heading }}</h1>
    {% if intro %}<p class="text-secondary">{{ intro }}</p>{% endif %}
    <form method="post" enctype="multipart/form-data" class="card card-body">
      {% csrf_token %}
      {% include "$app/_fields.html" %}
      <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
    </form>
  </div>
</div>''')
        self.write(o, self.T + "_fields.html", '''
{% for error in form.non_field_errors %}
  <div class="alert alert-danger">{{ error }}</div>
{% endfor %}
{% for field in form %}
  <div class="mb-3">
    <label class="form-label fw-semibold"
           {% if field.id_for_label %}for="{{ field.id_for_label }}"{% endif %}>{{ field.label }}</label>
    {{ field }}
    {% if field.help_text %}<div class="form-text">{{ field.help_text|safe }}</div>{% endif %}
    {% for error in field.errors %}
      <div class="text-danger small">{{ error }}</div>
    {% endfor %}
  </div>
{% endfor %}
''')
        self.append(o, f"{self.app}/static/{self.app}/style.css", '''
/* A group of checkboxes or radio buttons in one flexible row */
div.choice-list { display: flex; flex-wrap: wrap; gap: .4rem 1.25rem; }
div.choice-list label { cursor: pointer; }
input.choice-list { accent-color: var(--brand); margin-right: .35rem; }
''')
        self.replace(o, self.T + "$ent_list.html", '''$heading</h1>
''', '''$heading</h1>
  <a class="btn btn-brand" href="{% url '$ent_create' %}">Add $label</a>
''')

    def views9(self, o):
        self.replace(o, self.V, "from django.shortcuts", "from django.contrib import messages\nfrom django.shortcuts")
        self.replace(o, self.V, "        $ent = form.save()\n", '        $ent = form.save()\n        messages.success(request, "$Label added.")\n')
        self.append(o, self.V, '''

def $ent_update(request, pk):
    $ent = get_object_or_404($Model, pk=pk)
    form = $Form(request.POST or None, instance=$ent)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "$Label updated.")
        return redirect("$ent_detail", pk=$ent.pk)
    context = {"form": form, "heading": "Edit $label"}
    return render(request, "$app/form.html", context)


def $ent_delete(request, pk):
    $ent = get_object_or_404($Model, pk=pk)
    if request.method == "POST":
        $ent.delete()
        messages.success(request, "$Label deleted.")
        return redirect("$ent_list")
    return render(request, "$app/confirm_delete.html", {"object": $ent})
''')
        self.url(o, self.x("$ent_detail"), '''
    path("$url/<int:pk>/edit/", views.$ent_update, name="$ent_update"),
    path("$url/<int:pk>/delete/", views.$ent_delete, name="$ent_delete"),
''')
        self.page(o, "confirm_delete.html", "Delete", '''
<h1 class="h3">Delete "{{ object }}"?</h1>
<p>This cannot be undone.</p>
<form method="post">
  {% csrf_token %}
  <button class="btn btn-danger" type="submit">Yes, delete</button>
  <a class="btn btn-outline-secondary" href="{% url 'home' %}">Cancel</a>
</form>''')
        self.replace(o, self.T + "$ent_detail.html", "    <!-- buttons -->\n", '''    <a class="btn btn-outline-secondary btn-sm" href="{% url '$ent_update' $ent.pk %}">Edit</a>
    <a class="btn btn-outline-danger btn-sm" href="{% url '$ent_delete' $ent.pk %}">Delete</a>
''')
        self.replace(o, self.T + "base.html", "    {% block content %}", '''    {% for message in messages %}
      <div class="alert alert-{% if message.tags == 'error' %}danger{% else %}{{ message.tags }}{% endif %}">{{ message }}</div>
    {% endfor %}
    {% block content %}''')

    def owner11(self, o, m2m=False):
        """Views part of the owner lesson. The model part is written in the lesson file."""
        self.replace(o, self.V, "$Model.objects.all()", "$Model.objects.visible_to(request.user)")
        self.replace(o, self.V, "def $ent_detail(request, pk):\n    $ent = get_object_or_404($Model, pk=pk)", "def $ent_detail(request, pk):\n    $ent = get_object_or_404($Model.objects.visible_to(request.user), pk=pk)")
        for v in ("update", "delete"):
            self.replace(o, self.V, f"def $ent_{v}(request, pk):\n    $ent = get_object_or_404($Model, pk=pk)", f"def $ent_{v}(request, pk):\n    $ent = get_object_or_404($Model, pk=pk, owner=request.user)")
        extra = "        form.save_m2m()\n" if m2m else ""
        self.replace(o, self.V, "        $ent = form.save()\n", "        $ent = form.save(commit=False)\n        $ent.owner = request.user\n        $ent.save()\n" + extra)
        self.replace(o, self.T + "$ent_detail.html", "{% if user.is_authenticated %}", "{% if $ent.owner == user %}")

    def pagination(self, o):
        self.write(o, self.T + "_pagination.html", '''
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

    # ---- part 14: Gemini ----
    def ai_settings(self, o):
        S = "config/settings.py"
        o.append("requirements.txt", "python-dotenv>=1.0\nrequests>=2.32\n")
        o.write(".env.example", '''
# Copy this file to .env and add your key. Never upload .env to GitHub.
# Leave the key empty to use demo mode.
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
''')
        o.replace(S, "from pathlib import Path\n", "import os\nfrom pathlib import Path\n\nfrom dotenv import load_dotenv\n")
        o.replace(S, "BASE_DIR = Path(__file__).resolve().parent.parent\n", "BASE_DIR = Path(__file__).resolve().parent.parent\nload_dotenv(BASE_DIR / '.env')\n")
        o.append(S, '''
# AI settings. Without a key the app uses demo mode.
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')
''')

    AI_HEAD = '''
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
'''
    AI_CORE = '''

def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={"model": settings.GEMINI_MODEL, "input": prompt, "store": False},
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
'''

    # ---- part 17: charts ----
    def charts(self, o, calls):
        self.write(o, "$app/static/$app/dashboard.js".replace("$app", self.app), '''
const BRAND = "$color";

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
      datasets: { bar: { maxBarThickness: 42 } },
      plugins: { legend: { display: false } },
      ...options,
    },
  });
}
''' + calls)
        o.append(f"{self.app}/static/{self.app}/style.css", "\n.chart-box { position: relative; height: 260px; }\n")

    CHART_SCRIPTS = '''
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.js"></script>
<script src="{% static '$app/dashboard.js' %}"></script>'''

    def tiles(self, items):
        w = 12 // len(items)
        return '<div class="row g-3 mb-3">\n' + "".join(f'''  <div class="col-md-{w}"><div class="card card-body">
    <span class="text-secondary">{a}</span><strong class="fs-2">{b}</strong></div></div>
''' for a, b in items) + "</div>"

    def chart_cards(self, items):  # (heading, canvas id, aria label, data id, data)
        out = '<div class="row g-3">\n'
        for head, cid, aria, did, data in items:
            out += f'''  <div class="col-lg-6"><div class="card card-body">
    <h2 class="h6">{head}</h2>
    <div class="chart-box"><canvas id="{cid}" role="img" aria-label="{aria}"></canvas></div>
  </div></div>
'''
        return out + "</div>\n" + "\n".join(f'{{{{ {data}|json_script:"{did}" }}}}' for _, _, _, did, data in items)

    # ---- part 18: API ----
    def api_settings(self, o):
        S = "config/settings.py"
        o.append("requirements.txt", "djangorestframework>=3.16\n")
        o.replace(S, f"    '{self.app}',\n", f"    'rest_framework',\n    '{self.app}',\n")
        o.append(S, '''
# REST API settings
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_THROTTLE_CLASSES': ['rest_framework.throttling.UserRateThrottle'],
    'DEFAULT_THROTTLE_RATES': {'user': '60/min'},
}
''')
        o.write(f"{self.app}/api/__init__.py", "")
        self.replace(o, "config/urls.py", '    path("accounts/",', '    path("api/", include("$app.api.urls")),\n    path("accounts/",')

    # ---- part 19 ----
    def error_pages(self, o):
        root = f"{self.app}/templates/"
        self.write(o, root + "404.html", '''
{% extends "$app/base.html" %}

{% block title %}Page not found{% endblock %}

{% block content %}
<div class="text-center py-5">
  <h1>Page not found</h1>
  <p>This page does not exist, or you do not have permission to see it.</p>
  <a class="btn btn-brand" href="{% url 'home' %}">Go to home page</a>
</div>
{% endblock %}
''')
        self.write(o, root + "500.html", '''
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

    # ---- lesson texts that are the same idea in every project; `more` replaces or adds keys ----
    def lesson(self, base, more): return self.x({**base, **more})

    def L7(self, **more):
        return self.lesson(dict(
            title="List and detail pages",
            goal="Read $labels from the database and show them on a list page and a detail page.",
            outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
            analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
            concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
                      ("Primary key (pk)", "A unique number for every row."),
                      ("404", "The web's answer for `this page does not exist`.")],
            run=RUN, open=f"{HOST}/$url/",
            build=["Write `$ent_list` and `$ent_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `$ent_list.html` and `$ent_detail.html`.", "Add a $Menu link to the menu."],
            mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
                      ("`NoReverseMatch`", "Pass the number: `{% url '$ent_detail' $ent.pk %}`."),
                      ("`$ent_detail() got an unexpected keyword`", "The name in `<int:pk>` and in the function must match.")],
            task=["Create a page that lists all $labels from the database.", "Create a detail page for one $label.", "Show a 404 when the $label does not exist.", "Add a $Menu link to the menu."],
            done=["All sample $labels are visible", "/$url/999/ shows a 404 page"],
            extra="Show the total number of $labels beside the heading.",
            quiz=[("What does objects.all() return?", "A QuerySet with every row."),
                  ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
                  ("When is {% empty %} used?", "When the list in a for loop has no items.")]), more)

    def L8(self, **more):
        return self.lesson(dict(
            title="Forms: add $a_label",
            goal="Let visitors add $a_label with a safe, checked form.",
            outcomes=["Create a ModelForm", "Handle GET and POST in one view", "Protect a form with a CSRF token"],
            analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
            concepts=[("ModelForm", "A form that Django builds from a model."),
                      ("GET and POST", "GET asks to see a page. POST sends data to be saved."),
                      ("CSRF token", "A secret value that proves the form came from your own website.")],
            run=RUN, open=f"{HOST}/$url/add/",
            build=["Create `$app/forms.py` with `$Form`.", "Write the `$ent_create` view.", "Add `$url/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add a button on the list page."],
            mistakes=[("`CSRF verification failed`", "Add `{% csrf_token %}` inside the form tag."),
                      ("Nothing is saved", "Check that the form has `method=\"post\"`."),
                      ("Form has no style", "Check that `BootstrapMixin` is written before `forms.ModelForm`.")],
            task=["Create a ModelForm for $Model.", "Write a view that shows the form and saves it.", "Redirect to the new $label after saving.", "Show errors beside each field."],
            done=["The new $label appears in the list", "Refreshing the page does not add it twice"],
            extra="Add a placeholder text to one of the text fields.",
            quiz=[("Which method is used to send form data for saving?", "POST"),
                  ("What does is_valid() do?", "It checks all fields and collects the errors."),
                  ("Why redirect after saving?", "So a page refresh does not send the form again.")]), more)

    def L9(self, **more):
        return self.lesson(dict(
            title="Edit, delete and validation",
            outcomes=["Edit a saved row", "Delete safely with a confirm page", "Write your own validation rule"],
            analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
            concepts=[("CRUD", "Create, Read, Update, Delete: the four basic actions on data."),
                      ("Validation", "Checking data before it is saved."),
                      ("Messages", "One-time notes such as `$Label updated` shown on the next page.")],
            run=RUN, open=f"{HOST}/$url/",
            mistakes=[("Editing creates a second $label", "Pass `instance=$ent` to the form."),
                      ("Field becomes empty after saving", "Your `clean_` method must return the value."),
                      ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
            quiz=[("What does CRUD mean?", "Create, Read, Update, Delete."),
                  ("What does instance= do in a form?", "It connects the form to an existing row."),
                  ("Why delete only with POST?", "So a simple link or a web crawler cannot delete data.")]), more)

    def L11(self, **more):
        return self.lesson(dict(
            title="Private data for each user",
            goal="Connect every $label to its owner, so users can change only their own data.",
            outcomes=["Add a ForeignKey", "Filter data by the logged-in user", "Stop users from editing other people's data"],
            analogy="Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.",
            concepts=[("ForeignKey", "A link from one table to another. One user can have many $labels."),
                      ("Authorization", "Checking what you are allowed to do, after we know who you are."),
                      ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
            run=RUN, open=f"{HOST}/$url/",
            mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample rows have no owner."),
                      ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
                      ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
            quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
                  ("Why use commit=False?", "To add the owner before saving."),
                  ("Is hiding the Edit button enough?", "No. The view must also check the owner.")]), more)

    def L14(self, **more):
        return self.lesson(dict(
            title="Connect the Gemini AI",
            outcomes=["Keep an API key secret in .env", "Call an AI API from Python", "Handle errors with a fallback"],
            analogy="Calling an API is like phoning an expert. You ask a clear question and wait for the reply. If nobody picks up, you use your own notes, which is our demo mode.",
            concepts=[("API key", "A password for a service. Never put it in code or on GitHub."),
                      ("Prompt", "The instruction we send to the AI. Clear prompts give better answers."),
                      ("Fallback", "A second plan that keeps the app working when the first one fails.")],
            run=RUN,
            mistakes=[("Demo mode is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
                      ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
                      ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")],
            done=["The page works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
            quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
                  ("What is a fallback?", "A second plan used when the first one fails."),
                  ("What does the timeout do?", "It stops the app from waiting forever for an answer.")]), more)

    ASK_NOTE = ("def ask_gemini", 9, "The API call", ["The key goes in a header, not in the address.", "`timeout` stops us from waiting forever.", "`store: False` asks Google not to keep the chat for later use."])

    def L16(self, **more):
        return self.lesson(dict(
            title="Search, filters and pagination",
            outcomes=["Search in several fields", "Filter with a dropdown", "Split a long list into pages"],
            analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
            concepts=[("Query string", "The part of an address after `?`, such as `?q=music&page=2`."),
                      ("icontains", "Finds text anywhere and ignores capital letters."),
                      ("Paginator", "Django's tool that cuts a long list into pages.")],
            run=RUN,
            mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
                      ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
                      ("The list is empty after the change", "Loop over `page`, not `$ents`.")],
            quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
                  ("What does icontains do?", "It searches anywhere in the text and ignores upper/lower case."),
                  ("What does get_page do with page=9999?", "It returns the last page and does not crash.")]), more)

    PAGE_NOTE = ("$app/templates/$app/_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])

    def L17(self, **more):
        return self.lesson(dict(
            title="Dashboard and charts",
            analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
            concepts=[("Aggregation", "Asking the database for a count, average or total."),
                      ("Counter", "A Python tool that counts how often each item appears."),
                      ("Chart.js", "A free JavaScript library that draws charts.")],
            run=RUN, open=f"{HOST}/dashboard/",
            mistakes=[("Charts are empty", "Add some data first."),
                      ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
                      ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
            quiz=[("What does Counter do?", "It counts how often each item appears."),
                  ("Why use json_script?", "It passes data to JavaScript safely."),
                  ("Which chart is better for change over time?", "A line chart.")]), more)

    CHART_NOTE = ("$app/static/$app/dashboard.js", "function drawChart", 17, "Draw a chart", ["One function draws both charts.", "`type` is line or bar."])

    def L18(self, **more):
        return self.lesson(dict(
            title="Build a REST API",
            goal="Offer the same features as JSON, so a mobile app or another website can use them.",
            outcomes=["Create serializers", "Create API views with viewsets", "Test the API in the browser"],
            analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
            concepts=[("REST API", "Web addresses that send and receive data as JSON, not HTML."),
                      ("Serializer", "Changes a Python object into JSON and checks incoming data."),
                      ("ViewSet", "One class that gives list, detail, create and delete.")],
            run=RUN, open=f"{HOST}/api/ (login first)",
            build=["Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.", "Create the folder `$app/api/`.", "Write serializers, views and URLs.", "Include the API in `config/urls.py`.", "Log in and open `/api/`."],
            quiz=[("In which format does our API send data?", "JSON"),
                  ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
                  ("Why use the same service function in the page and the API?", "One place for the logic means fewer bugs.")]), more)

    def L19(self, tests, **more):
        return self.lesson(dict(
            title="Testing and error pages",
            goal="Write automatic tests for the main features and add friendly error pages.",
            outcomes=["Write tests for logic and pages", "Test security rules", "Create 404 and 500 pages"],
            analogy="Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.",
            run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py test"],
            expected=[f"The terminal shows `Ran {tests} tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
            mistakes=[("`Found 0 test(s)`", "Test names must start with `test_`."),
                      ("Tests call the real AI", "Use `patch` or set the key to empty in the test."),
                      ("My 404 page is not showing", "Django shows it only when `DEBUG = False`.")],
            quiz=[("Which command runs the tests?", "python manage.py test"),
                  ("Do tests change your real database?", "No, Django creates a temporary one."),
                  ("Why do we mock the AI?", "Tests must be fast, free and work without internet.")]), more)
