T = "analyzer/templates/analyzer/"

def code(o):
    o.write("analyzer/views.py", '''
from django.shortcuts import get_object_or_404, render

from .models import JobDescription


def home(request):
    steps = [
        {"title": "Upload your resume", "text": "PDF or text file."},
        {"title": "Choose a job", "text": "Use a sample or add your own."},
        {"title": "See the gap", "text": "Get a score and missing skills."},
    ]
    return render(request, "analyzer/home.html", {"steps": steps})


def about(request):
    return render(request, "analyzer/about.html")


def job_list(request):
    jobs = JobDescription.objects.all()
    return render(request, "analyzer/job_list.html", {"jobs": jobs})


def job_detail(request, pk):
    job = get_object_or_404(JobDescription, pk=pk)
    return render(request, "analyzer/job_detail.html", {"job": job})
''')
    o.replace("analyzer/urls.py", '''name="about"),
''', '''name="about"),
    path("jobs/", views.job_list, name="job_list"),
    path("jobs/<int:pk>/", views.job_detail, name="job_detail"),
''')
    o.write(T + "job_list.html", '''
{% extends "analyzer/base.html" %}

{% block title %}Jobs | Skill-Gap Analyzer{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-3">
  <h1 class="h3 mb-0">Job descriptions</h1>
</div>

<div class="row g-3">
  {% for job in jobs %}
  <div class="col-md-6">
    <div class="card h-100">
      <div class="card-body">
        <h2 class="h5 mb-1">{{ job.title }}</h2>
        <p class="text-secondary mb-2">{{ job.company|default:"Company not given" }}</p>
        <p>{{ job.description|truncatewords:18 }}</p>
        <a href="{% url 'job_detail' job.pk %}">Read more</a>
      </div>
    </div>
  </div>
  {% empty %}
  <p>No jobs found.</p>
  {% endfor %}
</div>
{% endblock %}
''')
    o.write(T + "job_detail.html", '''
{% extends "analyzer/base.html" %}

{% block title %}{{ job.title }} | Skill-Gap Analyzer{% endblock %}

{% block content %}
<a href="{% url 'job_list' %}">Back to jobs</a>
<div class="card mt-3">
  <div class="card-body">
    <h1 class="h3">{{ job.title }}</h1>
    <p class="text-secondary">
      {{ job.company|default:"Company not given" }} | Added {{ job.created_at|date:"d M Y" }}
    </p>
    {{ job.description|linebreaks }}
  </div>
</div>
{% endblock %}
''')
    o.replace(T + "base.html", '''          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">''', '''          <li class="nav-item"><a class="nav-link" href="{% url 'job_list' %}">Jobs</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'about' %}">''')
    o.replace(T + "home.html", '''href="{% url 'about' %}">How it works''', '''href="{% url 'job_list' %}">Browse jobs''')

LESSON = dict(
    title="List and detail pages",
    goal="Read jobs from the database and show them on a list page and a detail page.",
    outcomes=["Read rows with the ORM", "Use a number in the URL", "Return a proper 404 page when nothing is found"],
    analogy="A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.",
    concepts=[("ORM", "Django's way to talk to the database using Python, not SQL."),
              ("Primary key (pk)", "A unique number for every row."),
              ("404", "The web's answer for `this page does not exist`.")],
    code=[("analyzer/views.py", "def job_list", 8, "Two database views", ["`objects.all()` reads every job.", "`get_object_or_404` finds one job or shows a 404."]),
          ("analyzer/urls.py", 'path("jobs/"', 2, "A URL with a number", ["`<int:pk>` accepts only whole numbers.", "The number is passed to the view as `pk`."]),
          ("analyzer/templates/analyzer/job_list.html", "{% for job", 9, "Show each job", ["`truncatewords:18` shows only the start.", "`{% url %}` builds the link with the job's number."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/jobs/",
    build=["Write `job_list` and `job_detail` in `views.py`.", "Add two paths to `urls.py`.", "Create `job_list.html` and `job_detail.html`.", "Add a Jobs link to the menu."],
    expected=["`/jobs/` shows five job cards", "Read more opens the full job", "`/jobs/999/` shows Page not found"],
    mistakes=[("The list is empty", "Run `python manage.py seed_demo`."),
              ("`NoReverseMatch`", "Pass the job number: `{% url 'job_detail' job.pk %}`."),
              ("`job_detail() got an unexpected keyword`", "The name in `<int:pk>` and in the function must match.")],
    task=["Create a page that lists all jobs from the database.", "Create a detail page for one job.", "Show a 404 when the job does not exist.", "Add a Jobs link to the menu."],
    done=["All sample jobs are visible", "/jobs/999/ shows a 404 page"],
    extra="Show the total number of jobs beside the heading.",
    quiz=[("What does objects.all() return?", "A QuerySet with every row."),
          ("Why use get_object_or_404?", "To show a 404 page instead of crashing when a row is missing."),
          ("When is {% empty %} used?", "When the list in a for loop has no items.")])
