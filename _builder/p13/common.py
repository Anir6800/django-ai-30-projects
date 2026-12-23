"""Shared building blocks for this project's lessons. <<key>> is filled from P in text.py.

The CRUD, history, dashboard and API code has the same shape on many days, so it is written once here.
Each partNN.py adds the project's own code and lesson text.
"""
import re
from reuse import deep
from text import P

APP = P["app"]
T = f"{APP}/templates/{APP}/"
V, F, M, U, A = (f"{APP}/{x}.py" for x in ("views", "forms", "models", "urls", "admin"))
SEED = f"{APP}/management/commands/seed_demo.py"
RUN = ["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"]
URL = "http://127.0.0.1:8000/"


def fill(s): return re.sub(r"<<(\w+)>>", lambda m: str(P[m[1]]), s)


class Fill:
    def __init__(self, ops): self.ops, self.root, self.changed = ops, ops.root, ops.changed
    def write(self, p, t): self.ops.write(fill(p), fill(t))
    def replace(self, p, a, b): self.ops.replace(fill(p), fill(a), fill(b))
    def append(self, p, t): self.ops.append(fill(p), fill(t))
    def run(self, *a): return self.ops.run(*[fill(x) for x in a])


def part(code, lesson):
    return (lambda o: code(Fill(o))), deep(lesson, fill)


def page(title, body, load="", scripts=""):
    return ('{% extends "<<app>>/base.html" %}\n' + load + "\n{% block title %}" + title + " | <<brand>>{% endblock %}\n\n"
            "{% block content %}\n" + body.strip("\n") + "\n{% endblock %}\n" + (f"\n{{% block scripts %}}\n{scripts.strip()}\n{{% endblock %}}\n" if scripts else ""))


def nav(o, before, name, label):
    """Adds a menu link for logged-in users after the link that shows `before`."""
    o.replace(T + "base.html", f'">{before}</a></li>\n', f'''">{before}</a></li>
          <li class="nav-item"><a class="nav-link" href="{{% url '{name}' %}}">{label}</a></li>
''')


def first_private_nav(o, name, label):
    o.replace(T + "base.html", '''"><<Es>></a></li>
''', f'''"><<Es>></a></li>
          {{% if user.is_authenticated %}}
          <li class="nav-item"><a class="nav-link" href="{{% url '{name}' %}}">{label}</a></li>
          {{% endif %}}
''')


# ---------- Day 7: list and detail ----------
def part7(card, detail, n_text, last_look, **over):
    def code(o):
        o.replace(V, "from django.shortcuts import render\n", "from django.shortcuts import get_object_or_404, render\n\nfrom .models import <<E>>\n")
        o.append(V, '''

def <<e>>_list(request):
    context = {"<<vs>>": <<E>>.objects.all()}
    return render(request, "<<app>>/<<e>>_list.html", context)


def <<e>>_detail(request, pk):
    <<v>> = get_object_or_404(<<E>>, pk=pk)
    context = {"<<v>>": <<v>>}
    return render(request, "<<app>>/<<e>>_detail.html", context)
''')
        o.replace(U, '''name="about"),
''', '''name="about"),
    path("<<url>>/", views.<<e>>_list, name="<<e>>_list"),
    path("<<url>>/<int:pk>/", views.<<e>>_detail, name="<<e>>_detail"),
''')
        o.write(T + "<<e>>_list.html", page("<<Es>>", '''
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0"><<Es>></h1>
</div>

<div class="row g-3">
  {% for <<v>> in <<vs>> %}
  <div class="col-md-6">
    <div class="card h-100">
      <div class="card-body">
''' + card.strip("\n") + '''
        <a href="{% url '<<e>>_detail' <<v>>.pk %}">Read more</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No <<es>> found.</p>
  {% endfor %}
</div>'''))
        o.write(T + "<<e>>_detail.html", page("<<Eh>>", '''
<a href="{% url '<<e>>_list' %}">Back to <<es>></a>
<div class="card mt-3">
  <div class="card-body">
''' + detail.strip("\n") + '''
  </div>
</div>'''))
        o.replace(T + "base.html", '''          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">''', '''          <li class="nav-item"><a class="nav-link" href="{% url '<<e>>_list' %}"><<Es>></a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">''')
        o.replace(T + "home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url '<<e>>_list' %}">Browse <<es>>''')

    base = dict(
        title="List and detail pages",
        goal="Read <<es>> from the database and show them on a list page and a detail page.",
        outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
        analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
        concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
                  ("Primary key (pk)", "A unique number for every row."),
                  ("404", "The web's answer for `this page does not exist`.")],
        code=[(V, "def <<e>>_list", 8, "Two database views", ["`objects.all()` reads every <<eh>>.", "`get_object_or_404` finds one <<eh>> or shows a 404."]),
              (U, 'path("<<url>>/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
              (T + "<<e>>_list.html", "{% for <<v>>", 9, "Show each <<eh>>", ["The loop makes one card for every row.", "`{% url %}` builds the link with the row's number."])],
        run=RUN, open=URL + "<<url>>/",
        build=["Write `<<e>>_list` and `<<e>>_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `<<e>>_list.html` and `<<e>>_detail.html`.", "Add a <<Es>> link to the menu."],
        expected=[f"`/<<url>>/` shows {n_text}", last_look, "`/<<url>>/999/` shows Page not found"],
        mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
                  ("`NoReverseMatch`", "Pass the number: `{% url '<<e>>_detail' <<v>>.pk %}`."),
                  ("`<<e>>_detail() got an unexpected keyword`", "The name in `<int:pk>` and in the function must match.")],
        task=["Create a page that lists all <<es>> from the database.", "Create a detail page for one <<eh>>.", "Show a 404 when the <<eh>> does not exist.", "Add a <<Es>> link to the menu."],
        done=["All sample <<es>> are visible", "/<<url>>/999/ shows a 404 page"],
        extra="Show the total number of <<es>> beside the heading.",
        quiz=[("What does objects.all() return?", "A QuerySet with every row."),
              ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
              ("When is {% empty %} used?", "When the list in a for loop has no items.")])
    return part(code, {**base, **over})


# ---------- Day 8: add form ----------
def part8(fields, widgets, shows, empty_name, meta_lines=5, **over):
    """fields: python list text; widgets: the widgets line(s)."""
    def code(o):
        o.write(F, '''
from django import forms

from .models import <<E>>


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class <<F>>(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = <<E>>
        fields = ''' + fields + "\n        " + widgets + "\n")
        o.replace(V, '''from django.shortcuts import get_object_or_404, render

from .models''', '''from django.shortcuts import get_object_or_404, redirect, render

from .forms import <<F>>
from .models''')
        o.append(V, '''

def <<e>>_create(request):
    form = <<F>>(request.POST or None)
    if request.method == "POST" and form.is_valid():
        <<v>> = form.save()
        return redirect("<<e>>_detail", pk=<<v>>.pk)
    context = {"form": form, "heading": "Add <<ah>>"}
    return render(request, "<<app>>/form.html", context)
''')
        o.replace(U, '''    path("<<url>>/<int:pk>/",''', '''    path("<<url>>/add/", views.<<e>>_create, name="<<e>>_create"),
    path("<<url>>/<int:pk>/",''')
        o.write(T + "form.html", page("{{ heading }}", '''
<div class="row justify-content-center">
  <div class="col-lg-8">
    <h1 class="h3">{{ heading }}</h1>
    <form method="post" enctype="multipart/form-data" class="card card-body">
      {% csrf_token %}
      {% include "<<app>>/_fields.html" %}
      <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
    </form>
  </div>
</div>'''))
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
        o.replace(T + "<<e>>_list.html", '''<<Es>></h1>
''', '''<<Es>></h1>
  <a class="btn btn-brand" href="{% url '<<e>>_create' %}">Add <<eh>></a>
''')

    base = dict(
        title="Forms: add <<ah>>",
        goal="Let visitors add <<ah>> with a safe, checked form.",
        outcomes=["Create a ModelForm", "Handle GET and POST in one view", "Protect a form with a CSRF token"],
        analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
        concepts=[("ModelForm", "A form that Django builds from a model."),
                  ("GET and POST", "GET asks to see a page. POST sends data to be saved."),
                  ("CSRF token", "A secret value that proves the form came from your own website.")],
        code=[(F, "class <<F>>", meta_lines, "The form class", ["Only the listed `fields` appear.", "`widgets` changes how a field looks."]),
              (V, "def <<e>>_create", 7, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
              (T + "form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
        run=RUN, open=URL + "<<url>>/add/",
        build=["Create `<<app>>/forms.py` with `<<F>>`.", "Write the `<<e>>_create` view.", "Add `<<url>>/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add an Add <<eh>> button on the list page."],
        expected=[f"The form shows {shows}", "Saving opens the new <<eh>>'s page", f"An empty {empty_name} is not accepted"],
        mistakes=[("`CSRF verification failed`", "Add `{% csrf_token %}` inside the form tag."),
                  ("Nothing is saved", "Check that the form has `method=\"post\"`."),
                  ("Form has no style", "Check that `BootstrapMixin` is written before `forms.ModelForm`.")],
        task=["Create a ModelForm for <<E>>.", "Write a view that shows the form and saves it.", "Redirect to the new <<eh>> after saving.", "Show errors beside each field."],
        done=["A new <<eh>> appears in the list", "Refreshing the page does not add the <<eh>> twice"],
        extra=f"Add a placeholder text to the {empty_name} field.",
        quiz=[("Which method is used to send form data for saving?", "POST"),
              ("What does is_valid() do?", "It checks all fields and collects the errors."),
              ("Why redirect after saving?", "So a page refresh does not send the form again.")])
    return part(code, {**base, **over})


# ---------- Day 9: edit, delete, validation ----------
def part9(field, clean, rule, n_clean, extra, shell_after, **over):
    """shell_after: the last line(s) of the detail card; the buttons go below it. rule: e.g. 'reviews under 20 characters'."""
    def code(o):
        o.append(F, "\n" + clean.strip("\n") + "\n")
        o.replace(V, "from django.shortcuts", "from django.contrib import messages\nfrom django.shortcuts")
        o.replace(V, '''        <<v>> = form.save()
''', '''        <<v>> = form.save()
        messages.success(request, "<<Eh>> added.")
''')
        o.append(V, '''

def <<e>>_update(request, pk):
    <<v>> = get_object_or_404(<<E>>, pk=pk)
    form = <<F>>(request.POST or None, instance=<<v>>)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "<<Eh>> updated.")
        return redirect("<<e>>_detail", pk=<<v>>.pk)
    context = {"form": form, "heading": "Edit <<eh>>"}
    return render(request, "<<app>>/form.html", context)


def <<e>>_delete(request, pk):
    <<v>> = get_object_or_404(<<E>>, pk=pk)
    if request.method == "POST":
        <<v>>.delete()
        messages.success(request, "<<Eh>> deleted.")
        return redirect("<<e>>_list")
    return render(request, "<<app>>/confirm_delete.html", {"object": <<v>>})
''')
        o.replace(U, '''name="<<e>>_detail"),
''', '''name="<<e>>_detail"),
    path("<<url>>/<int:pk>/edit/", views.<<e>>_update, name="<<e>>_update"),
    path("<<url>>/<int:pk>/delete/", views.<<e>>_delete, name="<<e>>_delete"),
''')
        o.write(T + "confirm_delete.html", page("Delete", '''
<h1 class="h3">Delete "{{ object }}"?</h1>
<p>This cannot be undone.</p>
<form method="post">
  {% csrf_token %}
  <button class="btn btn-danger" type="submit">Yes, delete</button>
  <a class="btn btn-outline-secondary" href="{% url 'home' %}">Cancel</a>
</form>'''))
        o.replace(T + "<<e>>_detail.html", shell_after, shell_after + '''    <a class="btn btn-outline-secondary btn-sm" href="{% url '<<e>>_update' <<v>>.pk %}">Edit</a>
    <a class="btn btn-outline-danger btn-sm" href="{% url '<<e>>_delete' <<v>>.pk %}">Delete</a>
''')
        o.replace(T + "base.html", '''    {% block content %}''', '''    {% for message in messages %}
      <div class="alert alert-{% if message.tags == 'error' %}danger{% else %}{{ message.tags }}{% endif %}">{{ message }}</div>
    {% endfor %}
    {% block content %}''')

    base = dict(
        title="Edit, delete and validation",
        goal=f"Complete the CRUD features and refuse {rule}.",
        outcomes=["Edit a saved row", "Delete safely with a confirm page", "Write your own validation rule"],
        analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
        concepts=[("CRUD", "Create, Read, Update, Delete: the four basic actions on data."),
                  ("Validation", "Checking data before it is saved."),
                  ("Messages", "One-time notes such as `<<Eh>> updated` shown on the next page.")],
        code=[(F, f"def clean_{field}", n_clean, "Your own rule", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."]),
              (V, "def <<e>>_update", 9, "Edit an existing <<eh>>", ["`instance=<<v>>` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
              (V, "def <<e>>_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
        run=RUN, open=URL + "<<url>>/",
        build=[f"Add `clean_{field}` to `<<F>>`.", "Write the `<<e>>_update` and `<<e>>_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
        expected=["Edit opens a filled form", "A green message appears after each change", f"The form shows an error for {rule}"],
        mistakes=[("Editing creates a second <<eh>>", "Pass `instance=<<v>>` to the form."),
                  ("Field becomes empty after saving", "Your `clean_` method must return the value."),
                  ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
        task=["Add an edit page for <<es>>.", "Add a delete page that asks for confirmation.", f"Refuse {rule}.", "Show a success message after each action."],
        done=["You can add, edit and delete <<ah>>", "Wrong data is refused with a clear message"],
        extra=extra,
        quiz=[("What does CRUD mean?", "Create, Read, Update, Delete."),
              ("What does instance= do in a form?", "It connects the form to an existing row."),
              ("Why delete only with POST?", "So a simple link or a web crawler cannot delete data.")])
    return part(code, {**base, **over})


# ---------- Day 11: owner ----------
def part11(seed_pairs, heading, order_field="created_at", logged_in="self.filter(Q(owner=None) | Q(owner=user))", doc="Sample <<es>> (no owner) plus the user's own <<es>>.", **over):
    def code(o):
        o.replace(M, "from django.db import models\n", "from django.conf import settings\nfrom django.db import models\n" + ("from django.db.models import Q\n" if "Q(" in logged_in else ""))
        o.replace(M, '''class <<E>>(models.Model):
''', '''class <<Q>>(models.QuerySet):
    def visible_to(self, user):
        """''' + doc + '''"""
        if user.is_authenticated:
            return ''' + logged_in + '''
        return self.filter(owner=None)


class <<E>>(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="<<rel>>",
        help_text="Empty means a sample that everyone can see",
    )
''')
        text = (o.root / M).read_text(); i = text.index(f"class {P['E']}("); j = text.index("    class Meta:", i)
        (o.root / M).write_text(text[:j] + f"    objects = {P['Q']}.as_manager()\n\n" + text[j:])
        o.run("manage.py", "makemigrations", APP, "-n", "<<e>>_owner")
        o.replace(V, "<<E>>.objects.all()", "<<E>>.objects.visible_to(request.user)")
        o.replace(V, '''def <<e>>_detail(request, pk):
    <<v>> = get_object_or_404(<<E>>, pk=pk)''', '''def <<e>>_detail(request, pk):
    <<v>> = get_object_or_404(<<E>>.objects.visible_to(request.user), pk=pk)''')
        for x in ("update", "delete"):
            o.replace(V, f'''def <<e>>_{x}(request, pk):
    <<v>> = get_object_or_404(<<E>>, pk=pk)''', f'''def <<e>>_{x}(request, pk):
    <<v>> = get_object_or_404(<<E>>, pk=pk, owner=request.user)''')
        o.replace(V, '''        <<v>> = form.save()
''', '''        <<v>> = form.save(commit=False)
        <<v>>.owner = request.user
        <<v>>.save()
''')
        o.replace(T + "<<e>>_detail.html", "{% if user.is_authenticated %}", "{% if <<v>>.owner == user %}")
        o.replace(T + "<<e>>_list.html", heading, '''        <span class="badge {% if <<v>>.owner %}text-bg-success{% else %}text-bg-secondary{% endif %} float-end">
          {% if <<v>>.owner %}Mine{% else %}Sample{% endif %}
        </span>
''' + heading)
        o.replace(A, f'"{order_field}"]\n', f'"{order_field}", "owner"]\n')
        for a, b in seed_pairs: o.replace(SEED, a, b)

    base = dict(
        title="Private data for each user",
        goal="Connect every <<eh>> to its owner, so users can see and change only their own data.",
        outcomes=["Add a ForeignKey", "Filter data by the logged-in user", "Stop users from editing other people's data"],
        analogy="Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.",
        concepts=[("ForeignKey", "A link from one table to another. One user can have many <<es>>."),
                  ("Authorization", "Checking what you are allowed to do, after we know who you are."),
                  ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
        code=[(M, "class <<Q>>", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only sample <<es>>.", "Every page uses this same rule."]),
              (V, "def <<e>>_create", 8, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
              (V, "def <<e>>_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the <<eh>> exists."])],
        run=RUN, open=URL + "<<url>>/",
        build=["Add the `owner` field to `<<E>>`.", "Add `<<Q>>` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `<<e>>_create`.", "Use `owner=request.user` in edit and delete.", "Show a Mine or Sample badge."],
        expected=["Sample <<es>> have a grey badge", "Your own <<eh>> has a green badge and Edit/Delete buttons", "Another user cannot open your <<eh>>"],
        mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample <<es>> have no owner."),
                  ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
                  ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
        task=["Add an owner to each <<eh>>.", "Show users only sample <<es>> and their own <<es>>.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
        done=["User B gets a 404 when opening user A's <<eh>>", "Sample <<es>> cannot be edited by normal users"],
        extra="Add a page that shows only the user's own <<es>>.",
        quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
              ("Why use commit=False?", "To add the owner before saving."),
              ("Is hiding the Edit button enough?", "No. The view must also check the owner.")])
    return part(code, {**base, **over})


# ---------- Day 14: the parts of services/ai.py that never change ----------
ENV = '''
# Copy this file to .env and add your key. Never upload .env to GitHub.
# Leave the key empty to use demo mode.
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
'''
AI_HEAD = '''
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


'''
AI_CALL = '''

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


def ai_settings(o):
    o.append("requirements.txt", "python-dotenv>=1.0\nrequests>=2.32\n")
    o.write(".env.example", ENV)
    o.replace("config/settings.py", "from pathlib import Path\n", "import os\nfrom pathlib import Path\n\nfrom dotenv import load_dotenv\n")
    o.replace("config/settings.py", "BASE_DIR = Path(__file__).resolve().parent.parent\n", "BASE_DIR = Path(__file__).resolve().parent.parent\nload_dotenv(BASE_DIR / '.env')\n")
    o.append("config/settings.py", '''
# AI settings. Without a key the app uses demo mode.
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')
''')


AI_MISTAKES = [("Demo mode is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
               ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
               ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")]
AI_CONCEPTS = [("API key", "A password for a service. Never put it in code or on GitHub."),
               ("Prompt", "The instruction we send to the AI. Clear prompts give better answers."),
               ("Fallback", "A second plan that keeps the app working when the first one fails.")]
AI_KEY_STEP = "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`."
AI_PRIVACY_STEP = "Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details."
AI_BADGE = '''<span class="badge text-bg-light border">
      {% if SOURCE == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
    </span>'''


# ---------- Day 15: history of saved results ----------
def history(o, head, cells, empty, after, related="", detail_title="Result"):
    """List, detail and delete pages for the result model <<R>>. Its detail body is _result.html."""
    sel = f'.select_related({related})' if related else ".all()"
    o.append(V, f'''

@login_required
def <<r>>_list(request):
    <<rs>> = request.user.<<rs>>{sel}
    return render(request, "<<app>>/<<r>>_list.html", {{"<<rs>>": <<rs>>}})


@login_required
def <<r>>_detail(request, pk):
    <<r>> = get_object_or_404(<<R>>, pk=pk, owner=request.user)
    return render(request, "<<app>>/<<r>>_detail.html", {{"result": <<r>>}})


@login_required
def <<r>>_delete(request, pk):
    <<r>> = get_object_or_404(<<R>>, pk=pk, owner=request.user)
    if request.method == "POST":
        <<r>>.delete()
        messages.success(request, "<<Rh>> deleted.")
        return redirect("<<r>>_list")
    return render(request, "<<app>>/confirm_delete.html", {{"object": <<r>>}})
''')
    o.replace(U, "]\n", '''    path("history/", views.<<r>>_list, name="<<r>>_list"),
    path("history/<int:pk>/", views.<<r>>_detail, name="<<r>>_detail"),
    path("history/<int:pk>/delete/", views.<<r>>_delete, name="<<r>>_delete"),
]
''')
    ths = "".join(f"<th>{h}</th>" for h in head)
    tds = "\n".join(f"        <td>{c}</td>" for c in cells)
    o.write(T + "<<r>>_list.html", page("History", f'''
<h1 class="h3">My history</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th>{ths}<th></th></tr></thead>
    <tbody>
      {{% for <<r>> in <<rs>> %}}
      <tr>
        <td class="text-nowrap">{{{{ <<r>>.created_at|date:"d M Y" }}}}</td>
{tds}
        <td><a href="{{% url '<<r>>_detail' <<r>>.pk %}}">Open</a></td>
      </tr>
      {{% empty %}}
      <tr><td colspan="{len(head) + 2}">No results yet. {empty}</td></tr>
      {{% endfor %}}
    </tbody>
  </table>
</div>'''))
    o.write(T + "<<r>>_detail.html", page("Result", '''
<a href="{% url '<<r>>_list' %}">Back to history</a>
''' + detail_title.strip("\n") + '''
{% include "<<app>>/_result.html" %}
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url '<<r>>_delete' result.pk %}">Delete</a>'''))
    nav(o, after, "<<r>>_list", "History")


# ---------- Day 16: search, filter, pages ----------
def search_code(o, q_lines, placeholder, options, param, filter_code, label, per_page=4):
    o.replace(V, "from django.shortcuts", "from django.core.paginator import Paginator\nfrom django.db.models import Q\nfrom django.shortcuts")
    o.replace(V, '''    context = {"<<vs>>": <<E>>.objects.visible_to(request.user)}
    return render(request, "<<app>>/<<e>>_list.html", context)
''', '''    <<vs>> = <<E>>.objects.visible_to(request.user)
    query = request.GET.get("q", "").strip()
    if query:
        <<vs>> = <<vs>>.filter(
''' + "\n".join("            " + q for q in q_lines) + f'''
        )
    page = Paginator(<<vs>>, {per_page}).get_page(request.GET.get("page"))
    context = {{"page": page, "query": query}}
    return render(request, "<<app>>/<<e>>_list.html", context)
''')
    o.replace(V, '''    return render(request, "<<app>>/<<r>>_list.html", {"<<rs>>": <<rs>>})
''', f'''    {param} = request.GET.get("{param}", "")
{filter_code.strip(chr(10))}
    page = Paginator(<<rs>>, 10).get_page(request.GET.get("page"))
    context = {{"page": page, "{param}": {param}}}
    return render(request, "<<app>>/<<r>>_list.html", context)
''')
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
    J, H = T + "<<e>>_list.html", T + "<<r>>_list.html"
    o.replace(J, '''<div class="row g-3">
  {% for <<v>> in <<vs>> %}''', f'''<form class="input-group mb-3" method="get">
  <input class="form-control" type="search" name="q" value="{{{{ query }}}}"
         placeholder="{placeholder}" aria-label="Search <<es>>">
  <button class="btn btn-brand" type="submit">Search</button>
</form>

<div class="row g-3">
  {{% for <<v>> in page %}}''')
    o.replace(J, '''  {% endfor %}
</div>
{% endblock %}''', '''  {% endfor %}
</div>
{% include "<<app>>/_pagination.html" %}
{% endblock %}''')
    opts = "\n".join(f'''    <option value="{v}" {{% if {param} == "{v}" %}}selected{{% endif %}}>{t}</option>''' for v, t in options)
    o.replace(H, '''<div class="table-responsive">''', f'''<form class="d-flex gap-2 mb-3" method="get">
  <select class="form-select w-auto" name="{param}" aria-label="{label}">
    <option value="">All</option>
{opts}
  </select>
  <button class="btn btn-brand" type="submit">Filter</button>
</form>
<div class="table-responsive">''')
    o.replace(H, "in <<rs>> %}", "in page %}")
    o.replace(H, "No results yet.", "No results found.")
    o.replace(H, '''  </table>
</div>
''', '''  </table>
</div>
{% include "<<app>>/_pagination.html" %}
''')


def lesson16(word, fields, param_line, n_param, filter_title, filter_notes, n_list, **over):
    base = dict(
        title="Search, filters and pagination",
        goal="Help users find <<es>> and results quickly, even when there are hundreds.",
        outcomes=["Search in several fields", filter_title, "Split a long list into pages"],
        analogy="A library does not put all its books on one table. It has a search desk, sections and shelves. Search, filters and pages do the same work here.",
        concepts=[("Query string", f"The part of an address after `?`, such as `?q={word}&page=2`."),
                  ("icontains", "Finds text anywhere and ignores capital letters."),
                  ("Paginator", "Django's tool that cuts a long list into pages.")],
        code=[(V, "def <<e>>_list", n_list, "Search and paginate", ["`|` between `Q` objects means OR.", "`get_page` also handles wrong page numbers safely."]),
              (V, param_line, n_param, filter_title, filter_notes),
              (T + "_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word stays in the address."])],
        run=RUN, open=URL + f"<<url>>/?q={word}",
        build=["Read `q` from `request.GET` in `<<e>>_list`.", "Filter with `Q` objects.", "Use `Paginator` with 4 <<es>> per page.", "Create `_pagination.html`.", "Add a filter to the history page."],
        expected=[f"Searching `{word}` shows only matching <<es>>", "`/<<url>>/` shows 4 <<es>> and page numbers below them", "The search word stays when you change the page"],
        mistakes=[("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
                  ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
                  ("The list is empty after the change", "Loop over `page`, not `<<vs>>`.")],
        task=["Add a search box to the <<es>> page.", f"Search in {fields}.", "Show 4 <<es>> on each page.", "Add a filter to the history page."],
        done=[f"?q={word} shows only matching <<es>>", "Search and page number work together"],
        extra="Add a dropdown to sort <<es>> by newest or oldest.",
        quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
              ("What does icontains do?", "It searches anywhere in the text and ignores upper/lower case."),
              ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])
    return {**base, **over}


SCORE_FILTER = '''
    if level == "low":
        <<rs>> = <<rs>>.filter(score__lt=40)
    elif level == "medium":
        <<rs>> = <<rs>>.filter(score__gte=40, score__lt=70)
    elif level == "high":
        <<rs>> = <<rs>>.filter(score__gte=70)
'''
SCORE_OPTIONS = [("low", "Below 40"), ("medium", "40 to 69"), ("high", "70 and above")]


# ---------- Day 17: dashboard ----------
def dashboard(o, stats, cards, charts, start, after=None):
    """cards: (label, template expression). charts: (id, title, aria, type, js options)."""
    o.write(f"{APP}/services/stats.py", stats)
    text = (o.root / V).read_text(); last = [l for l in text.splitlines() if l.startswith("from .services.")][-1]
    lines = sorted({l for l in text.splitlines() if l.startswith("from .services.")} | {"from .services.stats import dashboard_stats"})
    block = "\n".join(l for l in text.splitlines() if l.startswith("from .services."))
    o.replace(V, block + "\n", "\n".join(lines) + "\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "<<app>>/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.replace(U, '''    path("history/",''', '''    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/",''')
    cs = "\n".join(f'''  <div class="col-md-4"><div class="card card-body h-100">
    <span class="text-secondary">{a}</span><strong class="fs-2">{{{{ {b} }}}}</strong></div></div>'''.replace("%}}", "}}%") for a, b in cards)
    ch = "\n".join(f'''  <div class="col-lg-6"><div class="card card-body">
    <h2 class="h6">{t}</h2>
    <div class="chart-box"><canvas id="{i}-chart" role="img" aria-label="{al}"></canvas></div>
  </div></div>''' for i, t, al, ty, op in charts)
    js = "\n".join(f'{{{{ stats.{i}_chart|json_script:"{i}-data" }}}}' for i, *_ in charts)
    o.write(T + "dashboard.html", page("Dashboard", f'''
<h1 class="h3">Dashboard</h1>
<div class="row g-3 mb-3">
{cs}
</div>

{{% if stats.count %}}
<div class="row g-3">
{ch}
</div>
{js}
{{% else %}}
<p>No results yet. {start}.</p>
{{% endif %}}''', load="{% load static %}\n", scripts='''
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.js"></script>
<script src="{% static '<<app>>/dashboard.js' %}"></script>'''))
    calls = "\n".join(f'drawChart("{i}-chart", "{i}-data", "{ty}", {op.strip()});' for i, t, al, ty, op in charts)
    o.write(f"{APP}/static/{APP}/dashboard.js", '''
const BRAND = "<<color>>";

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

''' + calls + "\n")
    o.append(f"{APP}/static/{APP}/style.css", "\n.chart-box { position: relative; height: 260px; }\n")
    o.replace(T + "base.html", '''          {% if user.is_authenticated %}
          <li''', '''          {% if user.is_authenticated %}
          <li class="nav-item"><a class="nav-link" href="{% url 'dashboard' %}">Dashboard</a></li>
          <li''')


def lesson17(**over):
    base = dict(
        title="Dashboard and charts",
        analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
        concepts=[("Aggregation", "Asking the database for an average, maximum or total."),
                  ("Counter", "A Python tool that counts how often each item appears."),
                  ("Chart.js", "A free JavaScript library that draws charts.")],
        run=RUN, open=URL + "dashboard/",
        mistakes=[("Charts are empty", "Save some results first."),
                  ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
                  ("The chart keeps growing", "Put the canvas in a box with a fixed height.")])
    return {**base, **over}


JS_NOTE = ["One function draws both charts.", "`type` is line or bar."]


# ---------- Day 18: API ----------
def api(o, e_fields, r_fields, r_read, run_import, run_call, e_route, r_route, ro=("",), create_doc="", fk="<<v>>", r_extra="", init=True):
    """List/read API for <<E>> and list/create/delete API for <<R>>."""
    o.append("requirements.txt", "djangorestframework>=3.16\n")
    o.replace("config/settings.py", f"    '{APP}',\n", f"    'rest_framework',\n    '{APP}',\n")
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
    def wrap(name, items, pad):
        out, line = [], f"{' ' * pad}{name} = ["
        for i, x in enumerate(items):
            add = f'"{x}"' + (", " if i < len(items) - 1 else "]")
            if len(line + add.rstrip()) > 88: out.append(line.rstrip()); line = " " * (pad + len(name) + 4)
            line += add
        return "\n".join(out + [line])
    o.write(f"{APP}/api/__init__.py", "")
    o.write(f"{APP}/api/serializers.py", '''
from rest_framework import serializers

from <<app>>.models import <<E>>, <<R>>


class <<E>>Serializer(serializers.ModelSerializer):
    class Meta:
        model = <<E>>
''' + wrap("fields", e_fields, 8) + '''


class <<R>>Serializer(serializers.ModelSerializer):
    class Meta:
        model = <<R>>
''' + wrap("fields", r_fields, 8) + "\n" + wrap("read_only_fields", r_read, 8) + "\n" + (f'''
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        user = self.context["request"].user
        # Users can choose only the <<es>> they can see.
        self.fields["{fk}"].queryset = <<E>>.objects.visible_to(user)
''' if init else r_extra))
    o.write(f"{APP}/api/views.py", f'''
from rest_framework import mixins, viewsets

from <<app>>.models import <<E>>
{run_import}

from .serializers import <<E>>Serializer, <<R>>Serializer


class <<E>>ViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = <<E>>Serializer

    def get_queryset(self):
        return <<E>>.objects.visible_to(self.request.user)


class <<R>>ViewSet(mixins.CreateModelMixin, mixins.DestroyModelMixin,
                   viewsets.ReadOnlyModelViewSet):
    serializer_class = <<R>>Serializer

    def get_queryset(self):
        return self.request.user.<<rs>>.all()

    def perform_create(self, serializer):
        serializer.instance = {run_call}
''')
    o.write(f"{APP}/api/urls.py", f'''
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("{e_route}", views.<<E>>ViewSet, basename="api-<<e>>")
router.register("{r_route}", views.<<R>>ViewSet, basename="api-<<r>>")

urlpatterns = router.urls
''')
    o.replace("config/urls.py", '''    path("accounts/",''', '''    path("api/", include("<<app>>.api.urls")),
    path("accounts/",''')


def lesson18(e_route, r_route, run_name, send, verb, **over):
    base = dict(
        title="Build a REST API",
        goal="Offer the same features as JSON, so a mobile app or another website can use them.",
        outcomes=["Create serializers", "Create API views with viewsets", "Test the API in the browser"],
        analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
        concepts=[("REST API", "Web addresses that send and receive data as JSON, not HTML."),
                  ("Serializer", "Changes a Python object into JSON and checks incoming data."),
                  ("ViewSet", "One class that gives list, detail, create and delete.")],
        code=[(f"{APP}/api/serializers.py", "class <<E>>Serializer", 4, "Object to JSON", ["`fields` decides what is visible in the API.", "The owner is not shown."]),
              (f"{APP}/api/views.py", "class <<R>>ViewSet", 10, "List, open, create, delete", ["Only the user's own results are returned.", f"It uses the same `{run_name}` as the web page."]),
              (f"{APP}/api/urls.py", "router = ", 5, "Automatic URLs", ["The router makes all addresses for us.", "`/api/` shows a list of them."])],
        run=RUN, open=URL + "api/ (login first)",
        build=["Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.", "Create the folder `<<app>>/api/`.", "Write serializers, views and URLs.", "Include the API in `config/urls.py`.", "Log in and open `/api/`."],
        expected=[f"`/api/{e_route}/` returns <<es>> as JSON", f"Sending {send} to `/api/{r_route}/` creates a result", "Guests get `403 Forbidden`"],
        mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
                  ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
                  ("`Invalid pk - object does not exist`", "Use the number of <<ah>> you can see.")],
        task=["Install Django REST Framework.", "Create a read-only API for <<es>>.", f"Create an API that {verb}.", "Allow only logged-in users."],
        done=[f"/api/{e_route}/ shows JSON after login", f"A POST to /api/{r_route}/ creates a new result"],
        extra="Add token login, so the API can be tested from Postman.",
        quiz=[("In which format does our API send data?", "JSON"),
              ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
              (f"Why reuse {run_name} in the API?", "One place for the logic means fewer bugs.")])
    return {**base, **over}


# ---------- Day 19: tests ----------
def error_pages(o):
    o.write(f"{APP}/templates/404.html", '''
{% extends "<<app>>/base.html" %}

{% block title %}Page not found{% endblock %}

{% block content %}
<div class="text-center py-5">
  <h1>Page not found</h1>
  <p>This page does not exist, or you do not have permission to see it.</p>
  <a class="btn btn-brand" href="{% url 'home' %}">Go to home page</a>
</div>
{% endblock %}
''')
    o.write(f"{APP}/templates/500.html", '''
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


def lesson19(logic, **over):
    base = dict(
        title="Testing and error pages",
        goal="Write automatic tests for the main features and add friendly error pages.",
        outcomes=["Write tests for logic and pages", "Test security rules", "Create 404 and 500 pages"],
        analogy="Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.",
        concepts=[("Unit test", f"Checks one small function, such as the {logic}."),
                  ("Test client", "A pretend browser that opens pages inside a test."),
                  ("Mock", "A fake replacement, so tests never call the real Gemini API.")],
        run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py test"],
        build=[f"Write tests for the {logic} first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test pages, login rules and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
        expected=["The terminal shows `Ran <<n_tests>> tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
        mistakes=[("`Found 0 test(s)`", "Test names must start with `test_`."),
                  ("Tests call the real AI", "Use `patch` or set the key to empty in the test."),
                  ("My 404 page is not showing", "Django shows it only when `DEBUG = False`.")],
        task=[f"Write 3 tests for the {logic}.", "Test that guests are sent to the login page.", "Test that users cannot open each other's data.", "Create your own 404 and 500 pages."],
        done=["python manage.py test ends with OK", f"If you break the {logic}, a test fails"],
        quiz=[("Which command runs the tests?", "python manage.py test"),
              ("Do tests change your real database?", "No, Django creates a temporary one."),
              ("Why do we mock the AI?", "Tests must be fast, free and work without internet.")])
    return {**base, **over}
