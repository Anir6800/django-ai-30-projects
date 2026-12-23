def code(o):
    T = "analyzer/templates/analyzer/"
    o.write("analyzer/static/analyzer/style.css", '''
:root {
  --brand: #0f766e;
  --brand-dark: #134e4a;
  --soft: #f0fdfa;
}

body { background: #f8fafc; }

.navbar { background: var(--brand-dark); }

.btn-brand { background: var(--brand); color: white; }
.btn-brand:hover { background: var(--brand-dark); color: white; }

.hero {
  background: var(--soft);
  border: 1px solid #99f6e4;
  border-radius: 1rem;
  padding: 3rem 2rem;
}

.step-number {
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 50%;
  background: var(--brand);
  color: white;
  display: grid;
  place-items: center;
  font-weight: bold;
}

.card { border-color: #e2e8f0; border-radius: .75rem; }
''')
    o.replace(T + "base.html", "<!doctype html>", "{% load static %}\n<!doctype html>")
    o.replace(T + "base.html", 'bootstrap.min.css">\n', 'bootstrap.min.css">\n  <link rel="stylesheet" href="{% static \'analyzer/style.css\' %}">\n')
    o.replace(T + "base.html", "navbar-dark bg-dark", "navbar-dark")
    o.write(T + "home.html", '''
{% extends "analyzer/base.html" %}

{% block content %}
<section class="hero mb-4">
  <h1 class="display-6 fw-bold">Find the skills missing from your resume</h1>
  <p class="lead">Compare your resume with any job description and know what to learn next.</p>
  <a class="btn btn-brand btn-lg" href="{% url 'about' %}">How it works</a>
</section>

<div class="row g-3">
  {% for step in steps %}
  <div class="col-md-4">
    <div class="card h-100">
      <div class="card-body">
        <div class="step-number mb-3">{{ forloop.counter }}</div>
        <h2 class="h5">{{ step.title }}</h2>
        <p class="mb-0 text-secondary">{{ step.text }}</p>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% endblock %}
''')
    o.replace("analyzer/views.py", '''    steps = ["Upload your resume", "Choose a job", "See your missing skills"]
''', '''    steps = [
        {"title": "Upload your resume", "text": "PDF or text file."},
        {"title": "Choose a job", "text": "Use a sample or add your own."},
        {"title": "See the gap", "text": "Get a score and missing skills."},
    ]
''')

LESSON = dict(
    title="Static files and home page design",
    goal="Add your own CSS file and turn the home page into a clean landing page.",
    outcomes=["Store CSS as a static file", "Load it in the base template", "Build a hero section and cards"],
    analogy="Templates are the walls of a house and static files are the paint. You can repaint without building the walls again.",
    concepts=[("Static file", "A file that is the same for every visitor: CSS, JavaScript or a logo."),
              ("Bootstrap grid", "A row has 12 columns. `col-md-4` takes 4, so three cards fit side by side."),
              ("CSS variable", "A named value such as `--brand`. Change it once and the whole site changes.")],
    code=[("analyzer/static/analyzer/style.css", ":root", 5, "Brand colours", ["Colours are saved once in `:root`.", "Use them anywhere with `var(--brand)`."]),
          ("analyzer/views.py", "def home", 7, "Richer data", ["Each step is now a dictionary.", "The template reads it with `step.title`."]),
          ("analyzer/templates/analyzer/home.html", "{% for step", 11, "One card per step", ["`forloop.counter` gives 1, 2, 3.", "`h-100` makes all cards equal in height."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py runserver"],
    build=["Create `analyzer/static/analyzer/style.css`.", "Add `{% load static %}` at the top of `base.html`.", "Link the CSS after the Bootstrap link.", "Redesign `home.html` with a hero and three cards."],
    expected=["The menu is dark teal", "A light teal box shows the headline and button", "Three numbered cards are side by side"],
    mistakes=[("CSS is not loading", "Restart the server after creating the static folder for the first time."),
              ("Old colours are still showing", "Do a hard refresh with Ctrl+F5."),
              ("`Invalid block tag 'static'`", "Add `{% load static %}` at the top of the template.")],
    task=["Create a CSS file inside the app's static folder.", "Load it in the base template.", "Design a hero section with a button.", "Show the three steps as Bootstrap cards."],
    done=["Your own colours are visible", "The cards stack on a small mobile screen"],
    extra="Choose your own brand colour and change only the CSS variables.",
    quiz=[("What is a static file?", "A file that does not change per user, such as CSS."),
          ("Why must our CSS come after Bootstrap?", "The later file wins when both style the same thing."),
          ("How many columns are in one Bootstrap row?", "12")])
