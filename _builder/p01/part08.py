T = "analyzer/templates/analyzer/"

def code(o):
    o.write("analyzer/forms.py", '''
from django import forms

from .models import JobDescription


class BootstrapMixin:
    """Adds Bootstrap classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            is_select = isinstance(field.widget, forms.Select)
            field.widget.attrs["class"] = "form-select" if is_select else "form-control"


class JobForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = JobDescription
        fields = ["title", "company", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 8})}
''')
    o.replace("analyzer/views.py", '''from django.shortcuts import get_object_or_404, render

from .models''', '''from django.shortcuts import get_object_or_404, redirect, render

from .forms import JobForm
from .models''')
    o.append("analyzer/views.py", '''

def job_create(request):
    form = JobForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        job = form.save()
        return redirect("job_detail", pk=job.pk)
    return render(request, "analyzer/form.html", {"form": form, "heading": "Add a job"})
''')
    o.replace("analyzer/urls.py", '''    path("jobs/<int:pk>/",''', '''    path("jobs/add/", views.job_create, name="job_create"),
    path("jobs/<int:pk>/",''')
    o.write(T + "form.html", '''
{% extends "analyzer/base.html" %}

{% block title %}{{ heading }} | Skill-Gap Analyzer{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-8">
    <h1 class="h3">{{ heading }}</h1>
    <form method="post" enctype="multipart/form-data" class="card card-body">
      {% csrf_token %}
      {% include "analyzer/_fields.html" %}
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
    o.replace(T + "job_list.html", '''Job descriptions</h1>
''', '''Job descriptions</h1>
  <a class="btn btn-brand" href="{% url 'job_create' %}">Add job</a>
''')

LESSON = dict(
    title="Forms: add a job",
    goal="Let visitors add a job description with a safe, checked form.",
    outcomes=["Create a ModelForm", "Handle GET and POST in one view", "Protect a form with a CSRF token"],
    analogy="A form is like a bank counter. The clerk checks your slip first. If something is missing, the slip comes back with a note. If it is correct, it goes into the register.",
    concepts=[("ModelForm", "A form that Django builds from a model."),
              ("GET and POST", "GET asks to see a page. POST sends data to be saved."),
              ("CSRF token", "A secret value that proves the form came from your own website.")],
    code=[("analyzer/forms.py", "class JobForm", 5, "The form class", ["Only the listed `fields` appear.", "`widgets` changes how a field looks."]),
          ("analyzer/views.py", "def job_create", 6, "Show, check, save", ["First visit: an empty form.", "After submit: `is_valid()` checks the data.", "`redirect` stops a double save on refresh."]),
          ("analyzer/templates/analyzer/form.html", "<form", 5, "The form in HTML", ["`{% csrf_token %}` is required for every POST form.", "`include` reuses the field layout in all forms."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/jobs/add/",
    build=["Create `analyzer/forms.py` with `JobForm`.", "Write the `job_create` view.", "Add `jobs/add/` to `urls.py`.", "Create `form.html` and `_fields.html`.", "Add an Add job button on the list page."],
    expected=["The form shows Title, Company and Description", "Saving opens the new job's page", "An empty title is not accepted"],
    mistakes=[("`CSRF verification failed`", "Add `{% csrf_token %}` inside the form tag."),
              ("Nothing is saved", "Check that the form has `method=\"post\"`."),
              ("Form has no style", "Check that `BootstrapMixin` is written before `forms.ModelForm`.")],
    task=["Create a ModelForm for JobDescription.", "Write a view that shows the form and saves it.", "Redirect to the new job after saving.", "Show errors beside each field."],
    done=["A new job appears in the list", "Refreshing the page does not add the job twice"],
    extra="Add a placeholder text to the title field.",
    quiz=[("Which method is used to send form data for saving?", "POST"),
          ("What does is_valid() do?", "It checks all fields and collects the errors."),
          ("Why redirect after saving?", "So a page refresh does not send the form again.")])
