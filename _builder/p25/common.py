"""Helpers shared by the lesson files of this project: names, reused templates and lesson defaults."""

RUN = ["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"]


class Kit:
    """Replaces @tokens@ such as @app@ or @e@, so shared code reads naturally in this project."""
    def __init__(self, **values):
        values["T"] = "{0}/templates/{0}/".format(values["app"])
        self.values = values

    def __call__(self, x):
        if isinstance(x, str):
            for k, v in self.values.items(): x = x.replace(f"@{k}@", v)
            return x
        if isinstance(x, dict): return {k: self(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)): return type(x)(self(v) for v in x)
        return x

    def ops(self, o): return KitOps(o, self)

    def lesson(self, base=None, **kw): return self({**(base or {}), **kw})


class KitOps:
    def __init__(self, o, kit): self.o, self.kit, self.root, self.changed = o, kit, o.root, o.changed
    def write(self, p, t): self.o.write(self.kit(p), self.kit(t))
    def replace(self, p, a, b): self.o.replace(self.kit(p), self.kit(a), self.kit(b))
    def append(self, p, t): self.o.append(self.kit(p), self.kit(t))
    def run(self, *a): return self.o.run(*[self.kit(x) for x in a])

    # ---- small steps used in several parts ----
    def nav(self, before, url, label, only_users=False):
        """Adds a menu link before the link with the text `before`."""
        f = self.root / self.kit("@T@base.html"); lines = f.read_text().splitlines(keepends=True)
        i = next(n for n, l in enumerate(lines) if f'">{before}</a></li>' in l)
        new = f"          <li class=\"nav-item\"><a class=\"nav-link\" href=\"{{% url '{url}' %}}\">{label}</a></li>\n"
        if only_users: new = "          {% if user.is_authenticated %}\n" + new + "          {% endif %}\n"
        lines.insert(i, new); self.o.write(self.kit("@T@base.html"), "".join(lines))

    def urls(self, after, *paths):
        """Adds URL lines after the URL with the name `after`."""
        self.replace("@app@/urls.py", f'name="{after}"),\n', f'name="{after}"),\n' + "".join(f"    {p},\n" for p in paths))

    def migration(self, name): self.run("manage.py", "makemigrations", "@app@", "-n", name)


def list_detail(o, steps, card, detail, heading):
    """Part 7: the list page and the detail page of the main model."""
    o.write("@app@/views.py", '''
from django.shortcuts import get_object_or_404, render

from .models import @Model@


def home(request):
    steps = [
''' + "".join(f'        {{"title": "{a}", "text": "{b}"}},\n' for a, b in steps) + '''    ]
    return render(request, "@app@/home.html", {"steps": steps})


def about(request):
    return render(request, "@app@/about.html")


def @e@_list(request):
    @es@ = @Model@.objects.all()
    return render(request, "@app@/@e@_list.html", {"@es@": @es@})


def @e@_detail(request, pk):
    @e@ = get_object_or_404(@Model@, pk=pk)
    return render(request, "@app@/@e@_detail.html", {"@e@": @e@})
''')
    o.urls("about", 'path("@es@/", views.@e@_list, name="@e@_list")', 'path("@es@/<int:pk>/", views.@e@_detail, name="@e@_detail")')
    o.write("@T@@e@_list.html", '''
{% extends "@app@/base.html" %}

{% block title %}@Es@ | @brand@{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">''' + heading + '''</h1>
</div>

<div class="row g-3">
  {% for @e@ in @es@ %}
  <div class="col-md-6">
    <div class="card h-100">
      <div class="card-body">
''' + card.strip("\n") + '''
        <a href="{% url '@e@_detail' @e@.pk %}">Read more</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No @es@ found.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write("@T@@e@_detail.html", '''
{% extends "@app@/base.html" %}

{% block title %}{{ @e@ }} | @brand@{% endblock %}

{% block content %}
<a href="{% url '@e@_list' %}">Back to @es@</a>
<div class="card mt-3">
  <div class="card-body">
''' + detail.strip("\n") + '''
  </div>
</div>
{% endblock %}
''')
    o.nav("About", "@e@_list".replace("@e@", o.kit("@e@")), o.kit("@Es@"))
    o.replace("@T@home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url '@e@_list' %}">Browse @es@''')


L7 = dict(
    title="List and detail pages",
    goal="Read @es@ from the database and show them on a list page and a detail page.",
    outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
    concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
              ("Primary key (pk)", "A unique number for every row."),
              ("404", "The web's answer for `this page does not exist`.")],
    code=[("@app@/views.py", "def @e@_list", 8, "Two database views", ["`objects.all()` reads every @e@.", "`get_object_or_404` finds one @e@ or shows a 404."]),
          ("@app@/urls.py", 'path("@es@/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("@T@@e@_list.html", "{% for @e@", 8, "Show each @e@", ["The HTML inside the loop is repeated for every @e@.", "`{% empty %}` below the card shows a message when the list has no rows."])],
    run=RUN, open="http://127.0.0.1:8000/@es@/",
    build=["Write `@e@_list` and `@e@_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `@e@_list.html` and `@e@_detail.html`.", "Add a @Es@ link to the menu."],
    mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
              ("`NoReverseMatch`", "Pass the number: `{% url '@e@_detail' @e@.pk %}`."),
              ("`@e@_detail() got an unexpected keyword`", "The name in `<int:pk>` and in the function must match.")],
    task=["Create a page that lists all @es@ from the database.", "Create a detail page for one @e@.", "Show a 404 when the @e@ does not exist.", "Add a @Es@ link to the menu."],
    done=["All sample @es@ are visible", "/@es@/999/ shows a 404 page"],
    extra="Show the total number of @es@ beside the heading.",
    quiz=[("What does objects.all() return?", "A QuerySet with every row."),
          ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
          ("When is {% empty %} used?", "When the list in a for loop has no items.")])


def add_form(o, fields, widgets=""):
    """Part 8: one form page that every later form can reuse."""
    o.write("@app@/forms.py", '''
from django import forms

from .models import @Model@


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-control"
            if isinstance(field.widget, forms.CheckboxSelectMultiple):
                css = "choice-list"
            elif isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input d-block"
            elif isinstance(field.widget, forms.Select):
                css = "form-select"
            field.widget.attrs["class"] = css


class @Form@(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = @Model@
        fields = ''' + fields + "\n" + widgets)
    o.replace("@app@/views.py", '''from django.shortcuts import get_object_or_404, render

from .models''', '''from django.shortcuts import get_object_or_404, redirect, render

from .forms import @Form@
from .models''')
    o.append("@app@/views.py", '''

def @e@_create(request):
    form = @Form@(request.POST or None)
    if request.method == "POST" and form.is_valid():
        @e@ = form.save()
        return redirect("@e@_detail", pk=@e@.pk)
    context = {"form": form, "heading": "Add @an@"}
    return render(request, "@app@/form.html", context)
''')
    o.replace("@app@/urls.py", '''    path("@es@/<int:pk>/",''', '''    path("@es@/add/", views.@e@_create, name="@e@_create"),
    path("@es@/<int:pk>/",''')
    o.write("@T@form.html", '''
{% extends "@app@/base.html" %}

{% block title %}{{ heading }} | @brand@{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-8">
    <h1 class="h3">{{ heading }}</h1>
    {% if intro %}<p class="text-secondary">{{ intro }}</p>{% endif %}
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "@app@/_fields.html" %}
      <button class="btn btn-brand" type="submit">{{ button|default:"Save" }}</button>
    </form>
  </div>
</div>
{% endblock %}
''')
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
    f = o.root / o.kit("@T@@e@_list.html"); t = f.read_text()
    o.write("@T@@e@_list.html", t.replace("</h1>\n</div>", '''</h1>
  <a class="btn btn-brand" href="{% url '@e@_create' %}">Add @e@</a>
</div>''', 1))
    o.append("@app@/static/@app@/style.css", '''
div.choice-list { display: flex; flex-wrap: wrap; gap: .25rem 1.25rem; }
''')


L8 = dict(
    title="Forms: add @an@",
    goal="Let visitors add @an@ with a safe, checked form.",
    outcomes=["Create a ModelForm", "Handle GET and POST in one view", "Protect a form with a CSRF token"],
    concepts=[("ModelForm", "A form that Django builds from a model."),
              ("GET and POST", "GET asks to see a page. POST sends data to be saved."),
              ("CSRF token", "A secret value that proves the form came from your own website.")],
    code=[("@app@/forms.py", "class @Form@", 6, "The form class", ["Only the listed `fields` appear.", "`BootstrapMixin` gives every field the Bootstrap look."]),
          ("@app@/views.py", "def @e@_create", 7, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          ("@T@form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    run=RUN, open="http://127.0.0.1:8000/@es@/add/",
    build=["Create `@app@/forms.py` with `@Form@`.", "Write the `@e@_create` view.", "Add `@es@/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add an Add @e@ button on the list page."],
    mistakes=[("`CSRF verification failed`", "Add `{% csrf_token %}` inside the form tag."),
              ("Nothing is saved", "Check that the form has `method=\"post\"`."),
              ("Form has no style", "Check that `BootstrapMixin` is written before `forms.ModelForm`.")],
    task=["Create a ModelForm for @Model@.", "Write a view that shows the form and saves it.", "Redirect to the new @e@ after saving.", "Show errors beside each field."],
    done=["A new @e@ appears in the list", "Refreshing the page does not add the @e@ twice"],
    extra="Add a placeholder text to the first field.",
    quiz=[("Which method is used to send form data for saving?", "POST"),
          ("What does is_valid() do?", "It checks all fields and collects the errors."),
          ("Why redirect after saving?", "So a page refresh does not send the form again.")])


def edit_delete(o, clean):
    """Part 9: edit, delete, messages and the project's own validation rule."""
    o.append("@app@/forms.py", clean)
    o.replace("@app@/views.py", "from django.shortcuts", "from django.contrib import messages\nfrom django.shortcuts")
    o.replace("@app@/views.py", '''        @e@ = form.save()
''', '''        @e@ = form.save()
        messages.success(request, "@E@ added.")
''')
    o.append("@app@/views.py", '''

def @e@_update(request, pk):
    @e@ = get_object_or_404(@Model@, pk=pk)
    form = @Form@(request.POST or None, instance=@e@)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "@E@ updated.")
        return redirect("@e@_detail", pk=@e@.pk)
    return render(request, "@app@/form.html", {"form": form, "heading": "Edit @e@"})


def @e@_delete(request, pk):
    @e@ = get_object_or_404(@Model@, pk=pk)
    if request.method == "POST":
        @e@.delete()
        messages.success(request, "@E@ deleted.")
        return redirect("@e@_list")
    return render(request, "@app@/confirm_delete.html", {"object": @e@})
''')
    o.urls("@e@_detail", 'path("@es@/<int:pk>/edit/", views.@e@_update, name="@e@_update")', 'path("@es@/<int:pk>/delete/", views.@e@_delete, name="@e@_delete")')
    o.write("@T@confirm_delete.html", '''
{% extends "@app@/base.html" %}

{% block title %}Delete | @brand@{% endblock %}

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
    o.replace("@T@@e@_detail.html", '''
  </div>
</div>
{% endblock %}''', '''
    <a class="btn btn-outline-secondary btn-sm" href="{% url '@e@_update' @e@.pk %}">Edit</a>
    <a class="btn btn-outline-danger btn-sm" href="{% url '@e@_delete' @e@.pk %}">Delete</a>
  </div>
</div>
{% endblock %}''')
    o.replace("@T@base.html", '''    {% block content %}''', '''    {% for message in messages %}
      <div class="alert alert-{% if message.tags == 'error' %}danger{% else %}{{ message.tags }}{% endif %}">{{ message }}</div>
    {% endfor %}
    {% block content %}''')


L9 = dict(
    title="Edit, delete and validation",
    outcomes=["Edit a saved row", "Delete safely with a confirm page", "Write your own validation rule"],
    concepts=[("CRUD", "Create, Read, Update, Delete: the four basic actions on data."),
              ("Validation", "Checking data before it is saved."),
              ("Messages", "One-time notes such as `@E@ updated` shown on the next page.")],
    run=RUN, open="http://127.0.0.1:8000/@es@/")
C9 = [("@app@/views.py", "def @e@_update", 8, "Edit an existing @e@", ["`instance=@e@` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
      ("@app@/views.py", "def @e@_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])]
M9 = [("Editing creates a second @e@", "Pass `instance=@e@` to the form."),
      ("Field becomes empty after saving", "Your `clean_` method must return the value."),
      ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")]
Q9 = [("What does CRUD mean?", "Create, Read, Update, Delete."),
      ("What does instance= do in a form?", "It connects the form to an existing row."),
      ("Why delete only with POST?", "So a simple link or a web crawler cannot delete data.")]


def owner(o, badge_before):
    """Part 11: rows without an owner are samples; other rows belong to one user."""
    M, V = "@app@/models.py", "@app@/views.py"
    o.replace(M, "from django.db import models\n", '''from django.conf import settings
from django.db import models
from django.db.models import Q
''')
    o.replace(M, '''class @Model@(models.Model):
''', '''class @Model@QuerySet(models.QuerySet):
    def visible_to(self, user):
        """Sample @es@ (no owner) plus the user's own @es@."""
        if user.is_authenticated:
            return self.filter(Q(owner=None) | Q(owner=user))
        return self.filter(owner=None)


class @Model@(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        null=True, blank=True, related_name="@es@",
        help_text="Empty means a sample @e@ that everyone can see",
    )
''')
    f = o.root / o.kit(M); t = f.read_text(); i = t.index(o.kit("class @Model@(models.Model)")); j = t.index("    class Meta:", i)
    o.write(M, t[:j] + o.kit("    objects = @Model@QuerySet.as_manager()\n\n") + t[j:])
    o.migration("@e@_owner")
    o.replace(V, "@Model@.objects.all()", "@Model@.objects.visible_to(request.user)")
    o.replace(V, '''def @e@_detail(request, pk):
    @e@ = get_object_or_404(@Model@, pk=pk)''', '''def @e@_detail(request, pk):
    @e@ = get_object_or_404(@Model@.objects.visible_to(request.user), pk=pk)''')
    for v in ("update", "delete"):
        o.replace(V, f'''def @e@_{v}(request, pk):
    @e@ = get_object_or_404(@Model@, pk=pk)''', f'''def @e@_{v}(request, pk):
    @e@ = get_object_or_404(@Model@, pk=pk, owner=request.user)''')
    o.replace(V, '''        @e@ = form.save()
''', '''        @e@ = form.save(commit=False)
        @e@.owner = request.user
        @e@.save()
''')
    o.replace("@T@@e@_detail.html", "{% if user.is_authenticated %}", "{% if @e@.owner == user %}")
    o.replace("@T@@e@_list.html", badge_before, '''        <span class="badge {% if @e@.owner %}text-bg-success{% else %}text-bg-secondary{% endif %} float-end">
          {% if @e@.owner %}My @e@{% else %}Sample{% endif %}
        </span>
''' + badge_before)


L11 = dict(
    title="Private data for each user",
    goal="Connect every @e@ to its owner, so users can see and change only their own data.",
    outcomes=["Add a ForeignKey", "Filter data by the logged-in user", "Stop users from editing other people's data"],
    concepts=[("ForeignKey", "A link from one table to another. One user can have many @es@."),
              ("Authorization", "Checking what you are allowed to do, after we know who you are."),
              ("Custom QuerySet", "Your own reusable filter, such as `visible_to(user)`.")],
    code=[("@app@/models.py", "class @Model@QuerySet", 6, "One rule, used everywhere", ["`Q(...) | Q(...)` means OR.", "Guests see only sample @es@.", "Every page uses this same rule."]),
          ("@app@/views.py", "def @e@_create", 8, "Save the owner", ["`commit=False` makes the object but does not save it yet.", "We set the owner from the login, never from the form."]),
          ("@app@/views.py", "def @e@_update", 3, "Block other users", ["The search includes `owner=request.user`.", "Other users get a 404, so they do not even learn that the @e@ exists."])],
    run=RUN, open="http://127.0.0.1:8000/@es@/",
    build=["Add the `owner` field to `@Model@`.", "Add `@Model@QuerySet` with `visible_to`.", "Run `makemigrations` and `migrate`.", "Set the owner in `@e@_create`.", "Use `owner=request.user` in edit and delete.", "Show a My @e@ or Sample badge."],
    expected=["Sample @es@ have a grey badge", "Your own @e@ has a green badge and Edit/Delete buttons", "Another user cannot open your @e@"],
    mistakes=[("`NOT NULL constraint failed`", "Use `null=True` because sample @es@ have no owner."),
              ("Only the buttons are hidden", "Hiding is not security. Check the owner in the view too."),
              ("`no such column: owner_id`", "Run `makemigrations` and `migrate`.")],
    task=["Add an owner to each @e@.", "Show users only sample @es@ and their own @es@.", "Allow only the owner to edit or delete.", "Test with two different accounts."],
    done=["User B gets a 404 when opening user A's @e@", "Sample @es@ cannot be edited by normal users"],
    extra="Add a page that shows only the user's own @es@.",
    quiz=[("Authentication or authorization: which one checks permission?", "Authorization."),
          ("Why use commit=False?", "To add the owner before saving."),
          ("Is hiding the Edit button enough?", "No. The view must also check the owner.")])


GEMINI_ENV = '''
# Copy this file to .env and add your key. Never upload .env to GitHub.
# Leave the key empty to use demo mode.
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
'''


def env(o, example=GEMINI_ENV, settings='''
# AI settings. Without a key the app uses demo mode.
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')
'''):
    """Part 14: read secret settings from .env."""
    o.append("requirements.txt", "python-dotenv>=1.0\nrequests>=2.32\n")
    o.write(".env.example", example)
    o.replace("config/settings.py", "from pathlib import Path\n", "import os\nfrom pathlib import Path\n\nfrom dotenv import load_dotenv\n")
    o.replace("config/settings.py", "BASE_DIR = Path(__file__).resolve().parent.parent\n", "BASE_DIR = Path(__file__).resolve().parent.parent\nload_dotenv(BASE_DIR / '.env')\n")
    o.append("config/settings.py", settings)


READ_ANSWER = '''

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
ASK_TEXT = '''

def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={"model": settings.GEMINI_MODEL, "input": prompt, "store": False},
        timeout=30,
    )
    response.raise_for_status()
    return read_answer(response.json())
''' + READ_ANSWER
ASK_JSON = '''

def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={
            "model": settings.GEMINI_MODEL, "input": prompt, "store": False,
            "response_format": {
                "type": "text", "mime_type": "application/json", "schema": SCHEMA,
            },
        },
        timeout=30,
    )
    response.raise_for_status()
    return json.loads(read_answer(response.json()))
''' + READ_ANSWER
AI_HEAD = '''import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
'''
KEY_STEPS = ["Copy `.env.example` to `.env`.", "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`."]
PRIVACY_STEP = "Privacy: on the free plan, Google may use what you send to improve its products. Never send personal details."
M14 = [("Demo mode is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
       ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
       ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")]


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


L16 = dict(
    title="Search, filters and pagination",
    concepts=[("Query string", "The part of an address after `?`, such as `?q=rain&page=2`."),
              ("icontains", "Finds text anywhere and ignores capital letters."),
              ("Paginator", "Django's tool that cuts a long list into pages.")],
    run=RUN,
    quiz=[("Which method is used for a search form, GET or POST?", "GET, because it only reads data and the link can be shared."),
          ("What does icontains do?", "It searches anywhere in the text and ignores upper/lower case."),
          ("What does get_page do with page=9999?", "It returns the last page and does not crash.")])
PAGES_SNIP = ("@T@_pagination.html", "{% for number", 5, "Page links", ["`{% querystring %}` changes only the page number.", "The search word and filters stay in the address."])
M16 = [("Search is lost on page 2", "Use `{% querystring page=number %}` for the links."),
       ("`Invalid block tag 'querystring'`", "You need Django 5.1 or newer."),
       ("The list is empty after the change", "Loop over `page`, not `@es@`.")]


def charts(o, calls):
    """Part 17: one small function draws every chart."""
    o.write("@app@/static/@app@/dashboard.js", '''
const BRAND = "@color@";

function drawChart(canvasId, dataId, type, options) {
  const element = document.getElementById(dataId);
  if (!element) return;
  const data = JSON.parse(element.textContent);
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

''' + calls.strip("\n") + "\n")
    o.append("@app@/static/@app@/style.css", "\n.chart-box { position: relative; height: 260px; }\n")


def dashboard_page(o, tiles, charts, count, empty):
    """tiles: (label, value). charts: (id, title, data key, description)."""
    h = '''
{% extends "@app@/base.html" %}
{% load static %}

{% block title %}Dashboard | @brand@{% endblock %}

{% block content %}
<h1 class="h3">Dashboard</h1>
<div class="row g-3 mb-3">
''' + "".join(f'''  <div class="col-md-{12 // len(tiles)}"><div class="card card-body h-100">
    <span class="text-secondary">{a}</span><strong class="fs-2">{b}</strong></div></div>
''' for a, b in tiles) + '''</div>

{% if ''' + count + ''' %}
<div class="row g-3">
''' + "".join(f'''  <div class="col-lg-6"><div class="card card-body">
    <h2 class="h6">{t}</h2>
    <div class="chart-box"><canvas id="{i}-chart" role="img" aria-label="{alt}"></canvas></div>
  </div></div>
''' for i, t, key, alt in charts) + "</div>\n" + "".join(f'{{{{ stats.{key}|json_script:"{i}-data" }}}}\n' for i, t, key, alt in charts) + '''{% else %}
''' + empty + '''
{% endif %}
{% endblock %}

{% block scripts %}
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.js"></script>
<script src="{% static '@app@/dashboard.js' %}"></script>
{% endblock %}
'''
    o.write("@T@dashboard.html", h)


L17 = dict(
    title="Dashboard and charts",
    concepts=[("Aggregation", "Asking the database for an average, a count or a total."),
              ("Counter", "A Python tool that counts how often each item appears."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    run=RUN, open="http://127.0.0.1:8000/dashboard/",
    mistakes=[("Charts are empty", "Use the app a few times first, so there is data to draw."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")])
JS_SNIP = ("@app@/static/@app@/dashboard.js", "function drawChart", 17, "Draw a chart", ["One function draws every chart.", "`type` is line, bar or doughnut.", "If the data is not on the page, nothing is drawn."])


def rest(o):
    """Part 18: Django REST Framework settings and the /api/ address."""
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
    o.replace("config/urls.py", '''    path("accounts/",''', '''    path("api/", include("@app@.api.urls")),
    path("accounts/",''')


L18 = dict(
    title="Build a REST API",
    goal="Offer the same features as JSON, so a mobile app or another website can use them.",
    outcomes=["Create serializers", "Create API views with viewsets", "Test the API in the browser"],
    concepts=[("REST API", "Web addresses that send and receive data as JSON, not HTML."),
              ("Serializer", "Changes a Python object into JSON and checks incoming data."),
              ("ViewSet", "One class that gives list, detail, create and delete.")],
    run=RUN, open="http://127.0.0.1:8000/api/ (login first)",
    build=["Install `djangorestframework` and add `rest_framework` to `INSTALLED_APPS`.", "Create the folder `@app@/api/`.", "Write serializers, views and URLs.", "Include the API in `config/urls.py`.", "Log in and open `/api/`."],
    extra="Add token login, so the API can be tested from Postman.")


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


L19 = dict(
    title="Testing and error pages",
    goal="Write automatic tests for the main features and add friendly error pages.",
    outcomes=["Write tests for logic and pages", "Test security rules", "Create 404 and 500 pages"],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py test"],
    mistakes=[("`Found 0 test(s)`", "Test names must start with `test_`."),
              ("Tests call the real service", "Use `patch`, or keep the key empty in the test."),
              ("My 404 page is not showing", "Django shows it only when `DEBUG = False`.")])


def privacy_fix(L, **changes):
    """Small wording changes in a reused lesson."""
    for path, value in changes.items(): L[path] = value
    return L
