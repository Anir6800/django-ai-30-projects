"""Building blocks shared by this author's projects. Every project folder has its own copy.

«name» in any text is replaced with the project's value from text.py (KIT).
"""
import re
from reuse import deep


class KitOps:
    """The builder's file operations, with «names» filled in."""
    def __init__(self, o, t): self.o, self.t, self.root, self.changed = o, t, o.root, o.changed
    def write(self, p, s): self.o.write(self.t(p), self.t(s))
    def replace(self, p, a, b): self.o.replace(self.t(p), self.t(a), self.t(b))
    def append(self, p, s): self.o.append(self.t(p), self.t(s))
    def run(self, *a): return self.o.run(*[self.t(x) for x in a])


class Kit:
    def __init__(self, **k): self.k = k

    def t(self, s):
        for _ in range(2): s = re.sub(r"«(\w+)»", lambda m: str(self.k[m[1]]), s)
        return s

    def ops(self, o): return KitOps(o, self.t)
    def lesson(self, base=None, **over): return deep({**(base or {}), **over}, self.t)


RUN = ["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"]
B = "«app»/templates/«app»/base.html"
T = "«app»/templates/«app»/"
V, F, M, U = "«app»/views.py", "«app»/forms.py", "«app»/models.py", "«app»/urls.py"


# ---------------------------------------------------------------- menu
def nav_block(o, label, name):
    """The first menu links that only logged-in users see."""
    o.replace(B, '''">«Es»</a></li>
''', f'''">«Es»</a></li>
          {{% if user.is_authenticated %}}
          <li class="nav-item"><a class="nav-link" href="{{% url '{name}' %}}">{label}</a></li>
          {{% endif %}}
''')


def nav_after(o, after, label, name):
    o.replace(B, f'''">{after}</a></li>
''', f'''">{after}</a></li>
          <li class="nav-item"><a class="nav-link" href="{{% url '{name}' %}}">{label}</a></li>
''')


# ---------------------------------------------------------------- part 7
def part07(o):
    o.replace(V, "from django.shortcuts import render\n", "from django.shortcuts import get_object_or_404, render\n\nfrom .models import «Model»\n")
    o.append(V, '''

def «e»_list(request):
    «es» = «Model».objects.all()
    return render(request, "«app»/«e»_list.html", {"«es»": «es»})


def «e»_detail(request, pk):
    «e» = get_object_or_404(«Model», pk=pk)
    return render(request, "«app»/«e»_detail.html", {"«e»": «e»})
''')
    o.replace(U, '''name="about"),
''', '''name="about"),
    path("«es»/", views.«e»_list, name="«e»_list"),
    path("«es»/<int:pk>/", views.«e»_detail, name="«e»_detail"),
''')
    o.write(T + "«e»_list.html", '''
{% extends "«app»/base.html" %}

{% block title %}«Es» | «brand»{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">«list_title»</h1>
</div>

<div class="row g-3">
  {% for «e» in «es» %}
  <div class="col-md-6">
    <div class="card h-100">
      <div class="card-body">
«card»
        <a href="{% url '«e»_detail' «e».pk %}">«read_more»</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No «es» found.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "«e»_detail.html", '''
{% extends "«app»/base.html" %}

{% block title %}«E» | «brand»{% endblock %}

{% block content %}
<a href="{% url '«e»_list' %}">Back to «es»</a>
<div class="card mt-3">
  <div class="card-body">
«detail»
  </div>
</div>
{% endblock %}
''')
    o.replace(B, '''          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">''', '''          <li class="nav-item"><a class="nav-link" href="{% url '«e»_list' %}">«Es»</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">''')
    o.replace(T + "home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url '«e»_list' %}">Browse «es»''')


L07 = dict(
    title="List and detail pages",
    goal="Read «es» from the database and show them on a list page and a detail page.",
    outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
    concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
              ("Primary key (pk)", "A unique number for every row."),
              ("404", "The web's answer for `this page does not exist`.")],
    code=[(V, "def «e»_list", 8, "Two database views", ["`objects.all()` reads every «e».", "`get_object_or_404` finds one «e» or shows a 404."]),
          (U, 'path("«es»/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."])],
    run=RUN, open="http://127.0.0.1:8000/«es»/",
    build=["Write `«e»_list` and `«e»_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `«e»_list.html` and `«e»_detail.html`.", "Add a «Es» link to the menu."],
    mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
              ("`NoReverseMatch`", "Pass the number: `{% url '«e»_detail' «e».pk %}`."),
              ("`«e»_detail() got an unexpected keyword`", "The name in `<int:pk>` and in the function must match.")],
    task=["Create a page that lists all «es» from the database.", "Create a detail page for one «e».", "Show a 404 when the «e» does not exist.", "Add a «Es» link to the menu."],
    done=["All sample «es» are visible", "/«es»/999/ shows a 404 page"],
    extra="Show the total number of «es» beside the heading.",
    quiz=[("What does objects.all() return?", "A QuerySet with every row."),
          ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
          ("When is {% empty %} used?", "When the list in a for loop has no items.")])


# ---------------------------------------------------------------- part 8
def part08(o):
    o.write(F, '''
from django import forms

from .models import «Model»


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class «Form»(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = «Model»
        fields = [«fields»]
        widgets = {«widgets»}
''')
    o.replace(V, '''import get_object_or_404, render

from .models''', '''import get_object_or_404, redirect, render

from .forms import «Form»
from .models''')
    o.append(V, '''

def «e»_create(request):
    form = «Form»(request.POST or None)
    if request.method == "POST" and form.is_valid():
        «e» = form.save()
        return redirect("«e»_detail", pk=«e».pk)
    context = {"form": form, "heading": "Add «a_e»"}
    return render(request, "«app»/form.html", context)
''')
    o.replace(U, '''    path("«es»/<int:pk>/",''', '''    path("«es»/add/", views.«e»_create, name="«e»_create"),
    path("«es»/<int:pk>/",''')
    o.write(T + "form.html", '''
{% extends "«app»/base.html" %}

{% block title %}{{ heading }} | «brand»{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-8">
    <h1 class="h3">{{ heading }}</h1>
    {% if note %}<p class="text-secondary">{{ note }}</p>{% endif %}
    <form method="post" enctype="multipart/form-data" class="card card-body">
      {% csrf_token %}
      {% include "«app»/_fields.html" %}
      <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
    </form>
  </div>
</div>
{% endblock %}
''')
    o.write(T + "_fields.html", '''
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
    o.replace(T + "«e»_list.html", '''«list_title»</h1>
''', '''«list_title»</h1>
  <a class="btn btn-brand" href="{% url '«e»_create' %}">Add «e»</a>
''')


L08 = dict(
    title="Forms: add «a_e»",
    goal="Let visitors add «a_e» with a safe, checked form.",
    outcomes=["Create a ModelForm", "Handle GET and POST in one view", "Protect a form with a CSRF token"],
    analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
    concepts=[("ModelForm", "A form that Django builds from a model."),
              ("GET and POST", "GET asks to see a page. POST sends data to be saved."),
              ("CSRF token", "A secret value that proves the form came from your own website.")],
    code=[(F, "class «Form»", 6, "The form class", ["Only the listed `fields` appear.", "`widgets` changes how a field looks."]),
          (V, "def «e»_create", 7, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          (T + "form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    run=RUN, open="http://127.0.0.1:8000/«es»/add/",
    build=["Create `«app»/forms.py` with `«Form»`.", "Write the `«e»_create` view.", "Add `«es»/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add an Add «e» button on the list page."],
    mistakes=[("`CSRF verification failed`", "Add `{% csrf_token %}` inside the form tag."),
              ("Nothing is saved", "Check that the form has `method=\"post\"`."),
              ("Form has no style", "Check that `BootstrapMixin` is written before `forms.ModelForm`.")],
    task=["Create a ModelForm for «Model».", "Write a view that shows the form and saves it.", "Redirect to the new «e» after saving.", "Show errors beside each field."],
    done=["A new «e» appears in the list", "Refreshing the page does not add the «e» twice"],
    extra="Add a placeholder text to one field.",
    quiz=[("Which method is used to send form data for saving?", "POST"),
          ("What does is_valid() do?", "It checks all fields and collects the errors."),
          ("Why redirect after saving?", "So a page refresh does not send the form again.")])


# ---------------------------------------------------------------- part 9 (forms.py rule comes from the project)
def part09(o):
    o.append(F, "«clean»")
    o.replace(V, "from django.shortcuts", "from django.contrib import messages\nfrom django.shortcuts")
    o.replace(V, '''        «e» = form.save()
''', '''        «e» = form.save()
        messages.success(request, "«E» added.")
''')
    o.append(V, '''

def «e»_update(request, pk):
    «e» = get_object_or_404(«Model», pk=pk)
    form = «Form»(request.POST or None, instance=«e»)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "«E» updated.")
        return redirect("«e»_detail", pk=«e».pk)
    context = {"form": form, "heading": "Edit «e»"}
    return render(request, "«app»/form.html", context)


def «e»_delete(request, pk):
    «e» = get_object_or_404(«Model», pk=pk)
    if request.method == "POST":
        «e».delete()
        messages.success(request, "«E» deleted.")
        return redirect("«e»_list")
    return render(request, "«app»/confirm_delete.html", {"object": «e»})
''')
    o.replace(U, '''name="«e»_detail"),
''', '''name="«e»_detail"),
    path("«es»/<int:pk>/edit/", views.«e»_update, name="«e»_update"),
    path("«es»/<int:pk>/delete/", views.«e»_delete, name="«e»_delete"),
''')
    o.write(T + "confirm_delete.html", '''
{% extends "«app»/base.html" %}

{% block title %}Delete | «brand»{% endblock %}

{% block content %}
<h1 class="h3">Delete "{{ object }}"?</h1>
<p>This cannot be undone.</p>
<form method="post">
  {% csrf_token %}
  <button class="btn btn-danger" type="submit">Yes, delete</button>
  <a class="btn btn-outline-secondary" href="{% url 'home' %}">Cancel</a>
</form>
{% endblock %}
''')
    o.replace(T + "«e»_detail.html", '''«detail»
''', '''«detail»
    <a class="btn btn-outline-secondary btn-sm" href="{% url '«e»_update' «e».pk %}">Edit</a>
    <a class="btn btn-outline-danger btn-sm" href="{% url '«e»_delete' «e».pk %}">Delete</a>
''')
    o.replace(B, '''    {% block content %}''', '''    {% for message in messages %}
      <div class="alert alert-{% if message.tags == 'error' %}danger{% else %}{{ message.tags }}{% endif %}">{{ message }}</div>
    {% endfor %}
    {% block content %}''')


L09 = dict(
    title="Edit, delete and validation",
    outcomes=["Edit a saved row", "Delete safely with a confirm page", "Write your own validation rule"],
    analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
    concepts=[("CRUD", "Create, Read, Update, Delete: the four basic actions on data."),
              ("Validation", "Checking data before it is saved."),
              ("Messages", "One-time notes such as `«E» updated` shown on the next page.")],
    run=RUN, open="http://127.0.0.1:8000/«es»/",
    mistakes=[("Editing creates a second «e»", "Pass `instance=«e»` to the form."),
              ("Field becomes empty after saving", "Your `clean_` method must return the value."),
              ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
    quiz=[("What does CRUD mean?", "Create, Read, Update, Delete."),
          ("What does instance= do in a form?", "It connects the form to an existing row."),
          ("Why delete only with POST?", "So a simple link or a web crawler cannot delete data.")])
C09 = [(V, "def «e»_update", 9, "Edit an existing «e»", ["`instance=«e»` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
       (V, "def «e»_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])]


# ---------------------------------------------------------------- part 11
def part11(o):
    o.replace(M, "from django.db import models\n", '''from django.conf import settings
from django.db import models
from django.db.models import Q
''')
    o.replace(M, '''class «Model»(models.Model):
''', '''class «Model»QuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample «es» (no owner) plus the user's own «es»."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class «Model»(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="«es»",
        help_text="Empty means a sample «e» that everyone can see",
    )
''')
    o.replace(M, '''    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:''', '''    created_at = models.DateTimeField(auto_now_add=True)

    objects = «Model»QuerySet.as_manager()

    class Meta:''')
    o.run("manage.py", "makemigrations", "«app»", "-n", "«e»_owner")
    o.replace(V, "«Model».objects.all()", "«Model».objects.visible_to(request.user)")
    o.replace(V, '''def «e»_detail(request, pk):
    «e» = get_object_or_404(«Model», pk=pk)''', '''def «e»_detail(request, pk):
    «e» = get_object_or_404(«Model».objects.visible_to(request.user), pk=pk)''')
    for v in ("update", "delete"):
        o.replace(V, f'''def «e»_{v}(request, pk):
    «e» = get_object_or_404(«Model», pk=pk)''', f'''def «e»_{v}(request, pk):
    «e» = get_object_or_404(«Model», pk=pk, owner=request.user)''')
    o.replace(V, '''        «e» = form.save()
''', '''        «e» = form.save(commit=False)
        «e».owner = request.user
        «e».save()
''')
    o.replace(T + "«e»_detail.html", "{% if user.is_authenticated %}", "{% if «e».owner == user %}")
    o.replace(T + "«e»_list.html", '''      <div class="card-body">
''', '''      <div class="card-body">
        <span class="badge {% if «e».owner %}text-bg-success{% else %}text-bg-secondary{% endif %} float-end ms-2">
          {% if «e».owner %}My «e»{% else %}Sample{% endif %}
        </span>
''')
    o.replace("«app»/admin.py", '"created_at"]', '"owner", "created_at"]')
    o.replace("«app»/management/commands/seed_demo.py", "«seed_key», defaults", "«seed_key», owner=None, defaults")


L11 = dict(
    title="Private data for each user",
    goal="Connect every «e» to its owner, so users can see and change only their own data.",
    outcomes=["Add a ForeignKey to the user", "Filter data by the logged-in user", "Stop users from editing other people's data"],
    analogy="Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.",
    concepts=[("Owner", "A link from each row to one user. One user can have many «es»."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
    code=[(M, "class «Model»QuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only sample «es».", "Every page uses this same rule."]),
          (V, "def «e»_create", 10, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          (V, "def «e»_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the «e» exists."])],
    run=RUN, open="http://127.0.0.1:8000/«es»/",
    build=["Add the `owner` field to `«Model»`.", "Add `«Model»QuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `«e»_create`.", "Use `owner=request.user` in edit and delete.", "Show a My «e» or Sample badge."],
    expected=["Sample «es» have a grey badge", "Your own «e» has a green badge and Edit/Delete buttons", "Another user cannot open your «e»"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample «es» have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each «e».", "Show users only sample «es» and their own «es».", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's «e»", "Sample «es» cannot be edited by normal users"],
    extra="Add a My «es» page that shows only the user's own «es».",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")])


# ---------------------------------------------------------------- part 14
def ai_setup(o):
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


AI_ASK = '''

def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={"model": settings.GEMINI_MODEL, "input": prompt, "store": False},
        timeout=30,
    )
    response.raise_for_status()
    return read_answer(response.json())
'''
AI_READ = '''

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
S_ASK = ("«app»/services/ai.py", "def ask_gemini", 9, "The API call", ["The key goes in a header, not in the address.", "`timeout` stops us from waiting forever.", "`store: False` asks Google not to keep the chat for later use."])
PRIVACY = "Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details."
KEYSTEP = "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`."
L14 = dict(
    outcomes=["Keep an API key secret in .env", "Call an AI API from Python", "Handle errors with a fallback"],
    analogy="Calling an API is like phoning an expert. You ask a clear question and wait for the reply. If nobody picks up, you use your own notes, which is our demo mode.",
    concepts=[("API key", "A password for a service. Never put it in code or on GitHub."),
              ("Prompt", "The instruction we send to the AI. Clear prompts give better answers."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    run=RUN,
    mistakes=[("Demo mode is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
              ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
              ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")],
    done=["The page works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"])


# ---------------------------------------------------------------- part 16
def pagination(o):
    o.write(T + "_pagination.html", '''
{% if page.paginator.num_pages > 1 %}
<nav class="mt-4" aria-label="Pages">
  <ul class="pagination flex-wrap">
    {% for number in page.paginator.page_range %}
    <li class="page-item {% if number == page.number %}active{% endif %}">
      <a class="page-link" href="{% querystring page=number %}">{{ number }}</a>
    </li>
    {% endfor %}
  </ul>
</nav>
{% endif %}
''')
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.shortcuts")


S_PAGES = (T + "_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])
L16 = dict(
    title="Search, filters and pagination",
    analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=python&page=2`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    run=RUN,
    mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
              ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
              ("The list is empty after the change", "Loop over `page`, not `«es»`.")],
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does icontains do?", "It searches anywhere in the text and ignores upper/lower case."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])


# ---------------------------------------------------------------- part 17
def dashboard(o, cards, line, bar, empty, line_max="100", menu_before=None):
    """cards: (label, template value). line/bar: (heading, axis name). empty: (text, url name, link text)."""
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "«app»/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.replace(U, '''    path("«es»/", ''', '''    path("dashboard/", views.dashboard, name="dashboard"),
    path("«es»/", ''')
    boxes = "\n".join(f'''  <div class="col-md-4"><div class="card card-body">
    <span class="text-secondary">{a}</span><strong class="fs-2">{b}</strong></div></div>''' for a, b in cards)
    o.write(T + "dashboard.html", f'''
{{% extends "«app»/base.html" %}}
{{% load static %}}

{{% block title %}}Dashboard | «brand»{{% endblock %}}

{{% block content %}}
<h1 class="h3">Dashboard</h1>
<div class="row g-3 mb-3">
{boxes}
</div>

{{% if stats.count %}}
<div class="row g-3">
  <div class="col-lg-6"><div class="card card-body">
    <h2 class="h6">{line[0]}</h2>
    <div class="chart-box"><canvas id="line-chart" role="img" aria-label="Line chart: {line[0]}"></canvas></div>
  </div></div>
  <div class="col-lg-6"><div class="card card-body">
    <h2 class="h6">{bar[0]}</h2>
    <div class="chart-box"><canvas id="bar-chart" role="img" aria-label="Bar chart: {bar[0]}"></canvas></div>
  </div></div>
</div>
{{{{ stats.line_chart|json_script:"line-data" }}}}
{{{{ stats.bar_chart|json_script:"bar-data" }}}}
{{% else %}}
<p>{empty[0]} <a href="{{% url '{empty[1]}' %}}">{empty[2]}</a>.</p>
{{% endif %}}
{{% endblock %}}

{{% block scripts %}}
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.js"></script>
<script src="{{% static '«app»/dashboard.js' %}}"></script>
{{% endblock %}}
''')
    y = "min: 0, max: 100, " if line_max else "beginAtZero: true, "
    o.write("«app»/static/«app»/dashboard.js", '''
const BRAND = "«color»";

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

drawChart("line-chart", "line-data", "line", {
  scales: { y: { %stitle: { display: true, text: "%s" } }, x: { ticks: { display: false } } },
});
drawChart("bar-chart", "bar-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "%s" } } },
});
''' % (y, line[1], bar[1]))
    o.append("«app»/static/«app»/style.css", "\n.chart-box { position: relative; height: 260px; }\n")
    o.replace(B, '''          {% if user.is_authenticated %}
          <li''', '''          {% if user.is_authenticated %}
          <li class="nav-item"><a class="nav-link" href="{% url 'dashboard' %}">Dashboard</a></li>
          <li''')


C17 = [(T + "dashboard.html", "{{ stats.line_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
       ("«app»/static/«app»/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`type` is line or bar."])]
L17 = dict(
    title="Dashboard and charts",
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("Aggregation", "Asking the database for an average, maximum or total."),
              ("Counter", "A Python tool that counts how often each item appears."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    run=RUN, open="http://127.0.0.1:8000/dashboard/",
    mistakes=[("Charts are empty", "Save some results first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    quiz=[("What does Avg do?", "It calculates the average in the database."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Which chart is better for progress over time?", "A line chart.")])


# ---------------------------------------------------------------- part 18
def api_setup(o):
    o.append("requirements.txt", "djangorestframework>=3.16\n")
    o.replace("config/settings.py", "    '«app»',\n", "    'rest_framework',\n    '«app»',\n")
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
    o.write("«app»/api/__init__.py", "")
    o.replace("config/urls.py", '''    path("accounts/",''', '''    path("api/", include("«app».api.urls")),
    path("accounts/",''')


L18 = dict(
    title="Build a REST API",
    goal="Offer the same features as JSON, so a mobile app or another website can use them.",
    outcomes=["Create serializers", "Create API views", "Test the API in the browser"],
    analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
    concepts=[("REST API", "Web addresses that send and receive data as JSON, not HTML."),
              ("Serializer", "Changes a Python object into JSON and checks incoming data."),
              ("ViewSet", "One class that gives several actions, such as list and detail.")],
    run=RUN, open="http://127.0.0.1:8000/api/ (login first)",
    build=["Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.", "Create the folder `«app»/api/`.", "Write serializers, views and URLs.", "Include the API in `config/urls.py`.", "Log in and open `/api/`."],
    extra="Add token login, so the API can be tested from Postman.",
    quiz=[("In which format does our API send data?", "JSON"),
          ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
          ("Why does the API use the same service functions as the pages?", "One place for the logic means fewer bugs.")])


# ---------------------------------------------------------------- part 19
def error_pages(o):
    o.write("«app»/templates/404.html", '''
{% extends "«app»/base.html" %}

{% block title %}Page not found{% endblock %}

{% block content %}
<div class="text-center py-5">
  <h1>Page not found</h1>
  <p>This page does not exist, or you do not have permission to see it.</p>
  <a class="btn btn-brand" href="{% url 'home' %}">Go to home page</a>
</div>
{% endblock %}
''')
    o.write("«app»/templates/500.html", '''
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


L19 = dict(
    title="Testing and error pages",
    goal="Write automatic tests for the main features and add friendly error pages.",
    outcomes=["Write tests for logic and pages", "Test security rules", "Create 404 and 500 pages"],
    analogy="Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.",
    concepts=[("Unit test", "Checks one small function, without opening any page."),
              ("Test client", "A pretend browser that opens pages inside a test."),
              ("Mock", "A fake replacement, so tests never call the real Gemini API.")],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py test"],
    build=["Write tests for the main logic first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test pages, login rules and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
    expected=["The terminal shows `Ran «tests» tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
    mistakes=[("`Found 0 test(s)`", "Test names must start with `test_`."),
              ("Tests call the real AI", "Use `patch` or set the key to empty in the test."),
              ("My 404 page is not showing", "Django shows it only when `DEBUG = False`.")],
    quiz=[("Which command runs the tests?", "python manage.py test"),
          ("Do tests change your real database?", "No, Django creates a temporary one."),
          ("Why do we mock the AI?", "Tests must be fast, free and work without internet.")])
