def code(o):
    T = "analyzer/templates/analyzer/"
    o.write(T + "base.html", '''
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Skill-Gap Analyzer{% endblock %}</title>
  <link rel="stylesheet"
        href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css">
</head>
<body>
  <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
    <div class="container">
      <a class="navbar-brand" href="{% url 'home' %}">Skill-Gap Analyzer</a>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse"
              data-bs-target="#menu" aria-label="Open menu">
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse" id="menu">
        <ul class="navbar-nav me-auto">
          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">About</a></li>
        </ul>
      </div>
    </div>
  </nav>

  <main class="container py-4">
    {% block content %}{% endblock %}
  </main>

  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
  {% block scripts %}{% endblock %}
</body>
</html>
''')
    o.write(T + "home.html", '''
{% extends "analyzer/base.html" %}

{% block content %}
<h1>Find the skills missing from your resume</h1>
<p class="lead">Compare your resume with any job description.</p>
<ul>
  {% for step in steps %}
    <li>{{ step }}</li>
  {% endfor %}
</ul>
{% endblock %}
''')
    o.write(T + "about.html", '''
{% extends "analyzer/base.html" %}

{% block title %}About | Skill-Gap Analyzer{% endblock %}

{% block content %}
<h1>About this project</h1>
<p>This app reads a resume and a job description, finds the skills in both,
   and shows which skills you still need to learn.</p>
{% endblock %}
''')
    o.write("analyzer/views.py", '''
from django.shortcuts import render


def home(request):
    steps = ["Upload your resume", "Choose a job", "See your missing skills"]
    return render(request, "analyzer/home.html", {"steps": steps})


def about(request):
    return render(request, "analyzer/about.html")
''')

LESSON = dict(
    title="Templates and Bootstrap layout",
    goal="Move the HTML out of Python into templates and add a Bootstrap menu shared by all pages.",
    outcomes=["Create a base template", "Extend it in other pages", "Send data from a view to a template"],
    analogy="base.html is like a printed letterhead. The top and bottom are always the same, and each page only fills in the middle.",
    concepts=[("Template", "An HTML file with special Django tags inside."),
              ("Template inheritance", "A page extends base.html and fills only its blocks."),
              ("Context", "The dictionary of values a view gives to its template.")],
    code=[("analyzer/views.py", "def home", 3, "Send data to a page", ["`render` joins a template with data.", "The dictionary key `steps` becomes a variable in the template."]),
          ("analyzer/templates/analyzer/home.html", "{% extends", 12, "Use the data", ["`{% extends %}` must be the first line.", "`{% for %}` repeats HTML for every item.", "`{{ step }}` prints one value."]),
          ("analyzer/templates/analyzer/base.html", "<main", 3, "The empty space in base.html", ["Child pages put their content inside this block.", "The menu above it is written only once."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py runserver"],
    build=["Create the folder `analyzer/templates/analyzer/`.", "Create `base.html` with the Bootstrap link and menu.", "Create `home.html` and `about.html` that extend it.", "Change both views to use `render`."],
    expected=["Both pages have the same dark menu", "The home page lists three steps", "Clicking About changes the page"],
    mistakes=[("`TemplateDoesNotExist`", "The path must be `analyzer/templates/analyzer/home.html`. The name analyzer appears twice."),
              ("Page has no Bootstrap style", "Check your internet connection and the CDN link."),
              ("`{{ step }}` shows nothing", "The name in the context must match the name in the template.")],
    task=["Create a base template with a Bootstrap menu.", "Create home and about templates that extend it.", "Send a list of three steps from the home view.", "Show the list using a for loop."],
    done=["Both pages share the same menu", "The three steps come from Python, not from HTML"],
    extra="Add a footer with the current year using {% now \"Y\" %}.",
    quiz=[("Which tag reuses base.html?", "{% extends %}"),
          ("How do we print a variable?", "With double curly braces: {{ name }}"),
          ("Why is analyzer written twice in the template path?", "So templates from different apps with the same file name do not mix.")])
