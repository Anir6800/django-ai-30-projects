"""Code and lesson parts used in several photo projects (2, 6, 11, 22, 29). Each project folder has its own copy."""

RUN = ["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"]


def fill(text, P):
    """Puts project names into shared code. P has: app, brand, Model, Form, e (entity), noun, nouns, url."""
    for key in ("APP", "BRAND", "MODEL", "FORM", "NOUNS", "NOUN", "ENTITY", "URL"):
        text = text.replace(f"%{key}%", P[key])
    return text


# ---------- templates ----------
FORM_HTML = '''
{% extends "%APP%/base.html" %}

{% block title %}{{ heading }} | %BRAND%{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-8">
    <h1 class="h3">{{ heading }}</h1>
    <form method="post" enctype="multipart/form-data" class="card card-body">
      {% csrf_token %}
      {% include "%APP%/_fields.html" %}
      <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
    </form>
  </div>
</div>
{% endblock %}
'''
FIELDS_HTML = '''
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
'''
CONFIRM_HTML = '''
{% extends "%APP%/base.html" %}

{% block title %}Delete | %BRAND%{% endblock %}

{% block content %}
<h1 class="h3">Delete "{{ object }}"?</h1>
<p>This cannot be undone.</p>
<form method="post">
  {% csrf_token %}
  <button class="btn btn-danger" type="submit">Yes, delete</button>
  <a class="btn btn-outline-secondary" href="{% url 'home' %}">Cancel</a>
</form>
{% endblock %}
'''
MESSAGES_HTML = '''    {% for message in messages %}
      <div class="alert alert-{% if message.tags == 'error' %}danger{% else %}{{ message.tags }}{% endif %}">{{ message }}</div>
    {% endfor %}
    {% block content %}'''
PAGINATION_HTML = '''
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
'''
NOT_FOUND_HTML = '''
{% extends "%APP%/base.html" %}

{% block title %}Page not found{% endblock %}

{% block content %}
<div class="text-center py-5">
  <h1>Page not found</h1>
  <p>This page does not exist, or you do not have permission to see it.</p>
  <a class="btn btn-brand" href="{% url 'home' %}">Go to home page</a>
</div>
{% endblock %}
'''
ERROR_HTML = '''
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Something went wrong</title></head>
<body style="font-family: sans-serif; text-align: center; padding: 4rem">
  <h1>Something went wrong</h1>
  <p>Please try again after a few minutes.</p>
  <a href="/">Go to home page</a>
</body>
</html>
'''
MIXIN = '''
from django import forms

from .models import %MODEL%


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"
'''


def nav(o, P, label, url, login=True, after=None):
    """Adds a menu link. Login-only links share one {% if %} block."""
    f = f"{P['APP']}/templates/{P['APP']}/base.html"
    text = (o.root / f).read_text()
    link = f'''          <li class="nav-item"><a class="nav-link" href="{{% url '{url}' %}}">{label}</a></li>\n'''
    about = '''          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">'''
    end = "          {% endif %}\n" + about
    if not login:
        o.replace(f, about, link + about)
    elif end in text:
        o.replace(f, end, link + end)
    else:
        o.replace(f, about, "          {% if user.is_authenticated %}\n" + link + end)


def add_messages(o, P):
    o.replace(f"{P['APP']}/templates/{P['APP']}/base.html", "    {% block content %}", MESSAGES_HTML)


# ---------- photos ----------
PHOTOS = '''
"""Checks an uploaded photo and makes a small, clean copy of it."""
from io import BytesIO
from uuid import uuid4

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

FORMATS = ["JPEG", "PNG", "WEBP"]
MAX_SIZE = 4 * 1024 * 1024  # 4 MB
MAX_PIXELS = 25_000_000
MAX_SIDE = 1200


class PhotoError(Exception):
    """A problem we can explain to the user."""


def open_photo(uploaded_file):
    if uploaded_file.size > MAX_SIZE:
        raise PhotoError("The photo is bigger than 4 MB.")
    try:
        uploaded_file.seek(0)
        photo = Image.open(uploaded_file, formats=FORMATS)
        if photo.width * photo.height > MAX_PIXELS:
            raise PhotoError("The photo has too many pixels. Please use a smaller one.")
        # Turn the photo the right way up. Reading all pixels also finds damaged files.
        return ImageOps.exif_transpose(photo).convert("RGB")
    except PhotoError:
        raise
    except Exception as error:
        raise PhotoError("Please upload a JPG, PNG or WEBP photo.") from error


def make_copy(photo):
    """A new JPEG has no hidden data, such as the place where the photo was taken."""
    small = photo.copy()
    small.thumbnail((MAX_SIDE, MAX_SIDE))
    buffer = BytesIO()
    small.save(buffer, "JPEG", quality=85)
    return ContentFile(buffer.getvalue(), name=f"{uuid4().hex}.jpg")
'''
MEDIA_SETTINGS = '''
# Uploaded photos. This folder is never public. A view checks who may see each photo.
MEDIA_ROOT = BASE_DIR / 'media'
'''
SEND_PHOTO = '''

def send_photo(photo):
    """Sends a saved photo to the browser."""
    try:
        return FileResponse(photo.open("rb"), content_type="image/jpeg")
    except (FileNotFoundError, ValueError):  # the file is missing or was never added
        raise Http404
'''

# ---------- Gemini ----------
AI_CORE = '''

def ask_gemini(parts, schema=None):
    body = {"model": settings.GEMINI_MODEL, "input": parts, "store": False}
    if schema:  # ask for JSON, so Python can read the answer
        body["response_format"] = {
            "type": "text", "mime_type": "application/json", "schema": schema,
        }
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json=body,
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
PHOTO_PART = '''

def photo_part(photo):
    """The photo as text (base64), because JSON cannot carry a file."""
    with photo.open("rb") as file:
        data = base64.b64encode(file.read()).decode()
    return {"type": "image", "data": data, "mime_type": "image/jpeg"}
'''


def ai_settings(o):
    o.append("requirements.txt", "python-dotenv>=1.0\nrequests>=2.32\n")
    o.write(".env.example", '''
# Copy this file to .env and add your key. Never upload .env to GitHub.
# Leave the key empty to use demo mode.
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
''')
    s = "config/settings.py"
    o.replace(s, "from pathlib import Path\n", "import os\nfrom pathlib import Path\n\nfrom dotenv import load_dotenv\n")
    o.replace(s, "BASE_DIR = Path(__file__).resolve().parent.parent\n", "BASE_DIR = Path(__file__).resolve().parent.parent\nload_dotenv(BASE_DIR / '.env')\n")
    o.append(s, '''
# AI settings. Without a key the app uses demo mode.
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')
''')


def api_settings(o, P):
    o.append("requirements.txt", "djangorestframework>=3.16\n")
    o.replace("config/settings.py", f"    '{P['APP']}',\n", f"    'rest_framework',\n    '{P['APP']}',\n")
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
    o.write(f"{P['APP']}/api/__init__.py", "")
    o.replace("config/urls.py", '''    path("accounts/",''', f'''    path("api/", include("{P['APP']}.api.urls")),
    path("accounts/",''')


def chart_js(o, P, colour, calls):
    o.write(f"{P['APP']}/static/{P['APP']}/dashboard.js", f'''
const BRAND = "{colour}";
''' + '''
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

''' + calls)
    o.append(f"{P['APP']}/static/{P['APP']}/style.css", "\n.chart-box { position: relative; height: 260px; }\n")


CHART_SCRIPTS = '''
{% block scripts %}
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.js"></script>
<script src="{% static '%APP%/dashboard.js' %}"></script>
{% endblock %}
'''


def number_cards(items):
    """[(label, template expression)] as a row of Bootstrap cards."""
    col = {3: 4, 4: 3}[len(items)]
    return '<div class="row g-3 mb-3">\n' + "".join(f'''  <div class="col-6 col-md-{col}"><div class="card card-body h-100">
    <span class="text-secondary">{a}</span><strong class="fs-2">{b}</strong></div></div>
''' for a, b in items) + "</div>\n"


def chart_card(title, canvas, label):
    return f'''  <div class="col-lg-6"><div class="card card-body">
    <h2 class="h6">{title}</h2>
    <div class="chart-box"><canvas id="{canvas}" role="img" aria-label="{label}"></canvas></div>
  </div></div>
'''


# ---------- tests ----------
TEST_HEAD = '''
from io import BytesIO
from unittest.mock import patch

import requests
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from PIL import Image
'''
TEST_PHOTO = '''
# Test photos stay in memory, so nothing is written to your media folder.
TEST_STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


def make_photo(colour="blue", **save_options):
    buffer = BytesIO()
    Image.new("RGB", (80, 60), colour).save(buffer, "JPEG", **save_options)
    return SimpleUploadedFile("photo.jpg", buffer.getvalue(), content_type="image/jpeg")
'''


def error_pages(o, P):
    o.write(f"{P['APP']}/templates/404.html", fill(NOT_FOUND_HTML, P))
    o.write(f"{P['APP']}/templates/500.html", ERROR_HTML)


# ---------- the CRUD code of parts 8 and 9 ----------
def form_page(o, P, form_class):
    app = P["APP"]; T = f"{app}/templates/{app}/"
    o.write(f"{app}/forms.py", fill(MIXIN, P) + "\n" + form_class)
    o.write(T + "form.html", fill(FORM_HTML, P)); o.write(T + "_fields.html", fill(FIELDS_HTML, P))
    o.replace(f"{app}/views.py", "from django.shortcuts import get_object_or_404, render\n\nfrom .models",
              f"from django.shortcuts import get_object_or_404, redirect, render\n\nfrom .forms import {P['FORM']}\nfrom .models")
    o.append(f"{app}/views.py", fill('''

def %ENTITY%_create(request):
    form = %FORM%(request.POST or None)
    if request.method == "POST" and form.is_valid():
        %ENTITY% = form.save()
        return redirect("%ENTITY%_detail", pk=%ENTITY%.pk)
    context = {"form": form, "heading": "Add %NOUN%"}
    return render(request, "%APP%/form.html", context)
''', P))
    o.replace(f"{app}/urls.py", fill('''    path("%URL%/<int:pk>/",''', P), fill('''    path("%URL%/add/", views.%ENTITY%_create, name="%ENTITY%_create"),
    path("%URL%/<int:pk>/",''', P))


def edit_delete(o, P):
    app = P["APP"]; T = f"{app}/templates/{app}/"; V = f"{app}/views.py"; name = P["ENTITY"].capitalize()
    o.replace(V, "from django.shortcuts", "from django.contrib import messages\nfrom django.shortcuts")
    o.replace(V, fill("        %ENTITY% = form.save()\n", P), fill("        %ENTITY% = form.save()\n", P) + f'        messages.success(request, "{name} added.")\n')
    o.append(V, fill('''

def %ENTITY%_update(request, pk):
    %ENTITY% = get_object_or_404(%MODEL%, pk=pk)
    form = %FORM%(request.POST or None, instance=%ENTITY%)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "NAME updated.")
        return redirect("%ENTITY%_detail", pk=%ENTITY%.pk)
    context = {"form": form, "heading": "Edit %ENTITY%"}
    return render(request, "%APP%/form.html", context)


def %ENTITY%_delete(request, pk):
    %ENTITY% = get_object_or_404(%MODEL%, pk=pk)
    if request.method == "POST":
        %ENTITY%.delete()
        messages.success(request, "NAME deleted.")
        return redirect("%ENTITY%_list")
    return render(request, "%APP%/confirm_delete.html", {"object": %ENTITY%})
''', P).replace("NAME", name))
    o.replace(f"{app}/urls.py", fill('''name="%ENTITY%_detail"),
''', P), fill('''name="%ENTITY%_detail"),
    path("%URL%/<int:pk>/edit/", views.%ENTITY%_update, name="%ENTITY%_update"),
    path("%URL%/<int:pk>/delete/", views.%ENTITY%_delete, name="%ENTITY%_delete"),
''', P))
    o.write(T + "confirm_delete.html", fill(CONFIRM_HTML, P))
    add_messages(o, P)


EDIT_LINKS = '''    <a class="btn btn-outline-secondary btn-sm" href="{% url '%ENTITY%_update' %ENTITY%.pk %}">Edit</a>
    <a class="btn btn-outline-danger btn-sm" href="{% url '%ENTITY%_delete' %ENTITY%.pk %}">Delete</a>
'''


# ---------- lessons that are nearly the same in these projects ----------
def lesson(**k):
    return dict({"run": RUN}, **k)


def lesson8(P, model_words, fields_line, extra, form_lines=5):
    f = lambda s: fill(s, P)
    return lesson(
        title=f("Forms: add %NOUN%"),
        goal=f"Let visitors add {P['NOUN']} with a safe, checked form.",
        outcomes=["Create a ModelForm", "Handle GET and POST in one view", "Protect a form with a CSRF token"],
        analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
        concepts=[("ModelForm", "A form that Django builds from a model."),
                  ("GET and POST", "GET asks to see a page. POST sends data to be saved."),
                  ("CSRF token", "A secret value that proves the form came from your own website.")],
        code=[(f("%APP%/forms.py"), f("class %FORM%"), form_lines, "The form class", ["Only the listed `fields` appear.", "`widgets` changes how a field looks."]),
              (f("%APP%/views.py"), f("def %ENTITY%_create"), 7, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
              (f("%APP%/templates/%APP%/form.html"), "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
        open=f("http://127.0.0.1:8000/%URL%/add/"),
        build=[f("Create `%APP%/forms.py` with `%FORM%`."), f("Write the `%ENTITY%_create` view."), f("Add `%URL%/add/` to `urls.py`."), "Create `form.html` and `_fields.html`.", "Add a button for the form on the list page."],
        expected=[fields_line, f("Saving opens the page of the new %ENTITY%"), "An empty required field is not accepted"],
        mistakes=[("`CSRF verification failed`", "Add `{% csrf_token %}` inside the form tag."),
                  ("Nothing is saved", "Check that the form has `method=\"post\"`."),
                  ("Form has no style", "Check that `BootstrapMixin` is written before `forms.ModelForm`.")],
        task=[f"Create a ModelForm for {model_words}.", "Write a view that shows the form and saves it.", f("Redirect to the new %ENTITY% after saving."), "Show errors beside each field."],
        done=[f("A new %ENTITY% appears in the list"), f("Refreshing the page does not add the %ENTITY% twice")],
        extra=extra,
        quiz=[("Which method is used to send form data for saving?", "POST"),
              ("What does is_valid() do?", "It checks all fields and collects the errors."),
              ("Why redirect after saving?", "So a page refresh does not send the form again.")])


def lesson9(P, rule_title, goal, clean_name, clean_lines, rule_expected, rule_task, rule_done, extra):
    f = lambda s: fill(s, P)
    return lesson(
        title="Edit, delete and validation", goal=goal,
        outcomes=["Edit a saved row", "Delete safely with a confirm page", "Write your own validation rule"],
        analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
        concepts=[("CRUD", "Create, Read, Update, Delete: the four basic actions on data."),
                  ("Validation", "Checking data before it is saved."),
                  ("Messages", f("One-time notes such as `%ENTITY% updated` shown on the next page."))],
        code=[(f("%APP%/forms.py"), f"def {clean_name}", clean_lines, rule_title, ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."]),
              (f("%APP%/views.py"), f("def %ENTITY%_update"), 8, f("Edit an existing %ENTITY%"), [f("`instance=%ENTITY%` fills the form with old data."), "`save()` changes that row and does not add a new one."]),
              (f("%APP%/views.py"), f("def %ENTITY%_delete"), 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
        open=f("http://127.0.0.1:8000/%URL%/"),
        build=[f("Add `" + clean_name + "` to `%FORM%`."), f("Write the `%ENTITY%_update` and `%ENTITY%_delete` views."), "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
        expected=["Edit opens a filled form", "A green message appears after each change", rule_expected],
        mistakes=[(f("Editing creates a second %ENTITY%"), f("Pass `instance=%ENTITY%` to the form.")),
                  ("Field becomes empty after saving", "Your `clean_` method must return the value."),
                  ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
        task=[f"Add an edit page for {P['NOUNS']}.", "Add a delete page that asks for confirmation.", rule_task, "Show a success message after each action."],
        done=[f("You can add, edit and delete %NOUN%"), rule_done],
        extra=extra,
        quiz=[("What does CRUD mean?", "Create, Read, Update, Delete."),
              ("What does instance= do in a form?", "It connects the form to an existing row."),
              ("Why delete only with POST?", "So a simple link or a web crawler cannot delete data.")])


AI_MISTAKES = [("Demo mode is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
               ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
               ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")]
AI_CONCEPTS = [("API key", "A password for a service. Never put it in code or on GitHub."),
               ("Vision AI", "An AI model that can read a photo together with a written question."),
               ("Fallback", "A second plan that keeps the app working when the first one fails.")]


def ai_build(P, last):
    return ["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.",
            "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.",
            "Load `.env` in settings.", "Write `services/ai.py`.", last,
            "Privacy: on the free plan, Google may use what you send to improve its products. Never send private photos."]


def lesson18(P, goal_apis, snips, expected, task, done, build_extra=None):
    f = lambda s: fill(s, P)
    return lesson(
        title="Build a REST API",
        goal="Offer the same features as JSON, so a mobile app or another website can use them.",
        outcomes=["Create serializers", "Create API views with viewsets", "Test the API in the browser"],
        analogy="A web page is a cooked meal on a plate. An API gives the raw ingredients in a box, so another cook (a mobile app) can prepare its own dish.",
        concepts=[("REST API", "Web addresses that send and receive data as JSON, not HTML."),
                  ("Serializer", "Changes a Python object into JSON and checks incoming data."),
                  ("ViewSet", "One class that gives list, detail, create and delete.")],
        code=snips, open="http://127.0.0.1:8000/api/ (login first)",
        build=["Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.", f("Create the folder `%APP%/api/`."), "Write serializers, views and URLs.", "Include the API in `config/urls.py`.", "Log in and open `/api/`."],
        expected=expected,
        mistakes=[("`403 Forbidden`", "Log in on the website first, then open the API."),
                  ("`TemplateDoesNotExist: rest_framework/api.html`", "Add `rest_framework` to `INSTALLED_APPS`."),
                  ("`Invalid pk - object does not exist`", "The number is wrong, or that row belongs to another user.")],
        task=task, done=done, extra="Add token login, so the API can be tested from Postman.",
        quiz=[("In which format does our API send data?", "JSON"),
              ("What is the job of a serializer?", "It changes objects to JSON and checks incoming data."),
              ("Why does the API use the same service functions as the pages?", "One place for the logic means fewer bugs.")])


def lesson19(P, count, logic, snips, task_logic, done_break, extra):
    f = lambda s: fill(s, P)
    return lesson(
        title="Testing and error pages",
        goal="Write automatic tests for the main features and add friendly error pages.",
        outcomes=["Write tests for logic and pages", "Test security rules", "Create 404 and 500 pages"],
        analogy="Tests are like the safety check before a bus leaves. Brakes, lights and doors are checked every time, so nobody discovers a problem on the road.",
        concepts=[("Unit test", f"Checks one small function, such as {logic}."),
                  ("Test client", "A pretend browser that opens pages inside a test."),
                  ("Mock", "A fake replacement, so tests never call the real Gemini API.")],
        code=snips, run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py test"],
        build=["Write the logic tests first, because they are the easiest.", "Add tests for demo mode and a fake Gemini answer.", "Test pages, login rules and private data.", "Add `404.html` and `500.html` in the templates folder.", "Run `python manage.py test`."],
        expected=[f"The terminal shows `Ran {count} tests` and `OK`", "Every test uses a temporary database, so your data is safe", "With `DEBUG = False`, a wrong address shows your own 404 page"],
        mistakes=[("`Found 0 test(s)`", "Test names must start with `test_`."),
                  ("Tests call the real AI", "Use `patch` or set the key to empty in the test."),
                  ("My 404 page is not showing", "Django shows it only when `DEBUG = False`.")],
        task=[task_logic, "Test that guests are sent to the login page.", "Test that users cannot open each other's data.", "Create your own 404 and 500 pages."],
        done=["python manage.py test ends with OK", done_break], extra=extra,
        quiz=[("Which command runs the tests?", "python manage.py test"),
              ("Do tests change your real database?", "No, Django creates a temporary one."),
              ("Why do we mock the AI?", "Tests must be fast, free and work without internet.")])


# ---------- sample photos, drawn with Pillow (no downloads) ----------
def canvas(w=800, h=600, top=(236, 232, 224), bottom=(205, 196, 182), seed=1):
    """A soft table-like background, drawn at double size for smooth edges."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (w * 2, h * 2))
    d = ImageDraw.Draw(img)
    for y in range(h * 2):
        t = y / (h * 2)
        d.line([(0, y), (w * 2, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return img, d


def finish(img, path, seed=1, blur=1.2, noise=7):
    import random
    from PIL import Image, ImageFilter
    img = img.resize((img.width // 2, img.height // 2), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    rnd = random.Random(seed)
    grain = Image.frombytes("L", (200, 150), bytes(128 + rnd.randint(-noise, noise) for _ in range(30000))).resize(img.size)
    from PIL import ImageChops
    img = ImageChops.add(img, Image.merge("RGB", [grain] * 3), scale=1, offset=-128)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "JPEG", quality=88)


def add_sample(o, name, draw):
    draw(o.root / name)
    o.changed[name] = "new"
