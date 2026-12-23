T = "analyzer/templates/analyzer/"

def code(o):
    o.append("analyzer/forms.py", '''
    def clean_description(self):
        text = self.cleaned_data["description"].strip()
        if len(text) < 50:
            raise forms.ValidationError("Please write at least 50 characters.")
        return text
''')
    o.replace("analyzer/views.py", "from django.shortcuts", "from django.contrib import messages\nfrom django.shortcuts")
    o.replace("analyzer/views.py", '''        job = form.save()
''', '''        job = form.save()
        messages.success(request, "Job added.")
''')
    o.append("analyzer/views.py", '''

def job_update(request, pk):
    job = get_object_or_404(JobDescription, pk=pk)
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Job updated.")
        return redirect("job_detail", pk=job.pk)
    return render(request, "analyzer/form.html", {"form": form, "heading": "Edit job"})


def job_delete(request, pk):
    job = get_object_or_404(JobDescription, pk=pk)
    if request.method == "POST":
        job.delete()
        messages.success(request, "Job deleted.")
        return redirect("job_list")
    return render(request, "analyzer/confirm_delete.html", {"object": job})
''')
    o.replace("analyzer/urls.py", '''name="job_detail"),
''', '''name="job_detail"),
    path("jobs/<int:pk>/edit/", views.job_update, name="job_update"),
    path("jobs/<int:pk>/delete/", views.job_delete, name="job_delete"),
''')
    o.write(T + "confirm_delete.html", '''
{% extends "analyzer/base.html" %}

{% block title %}Delete | Skill-Gap Analyzer{% endblock %}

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
    o.replace(T + "job_detail.html", '''    {{ job.description|linebreaks }}
''', '''    {{ job.description|linebreaks }}
    <a class="btn btn-outline-secondary btn-sm" href="{% url 'job_update' job.pk %}">Edit</a>
    <a class="btn btn-outline-danger btn-sm" href="{% url 'job_delete' job.pk %}">Delete</a>
''')
    o.replace(T + "base.html", '''    {% block content %}''', '''    {% for message in messages %}
      <div class="alert alert-{% if message.tags == 'error' %}danger{% else %}{{ message.tags }}{% endif %}">{{ message }}</div>
    {% endfor %}
    {% block content %}''')

LESSON = dict(
    title="Edit, delete and validation",
    goal="Complete the CRUD features and check that descriptions are long enough to be useful.",
    outcomes=["Edit a saved row", "Delete safely with a confirm page", "Write your own validation rule"],
    analogy="CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.",
    concepts=[("CRUD", "Create, Read, Update, Delete: the four basic actions on data."),
              ("Validation", "Checking data before it is saved."),
              ("Messages", "One-time notes such as `Job updated` shown on the next page.")],
    code=[("analyzer/forms.py", "def clean_description", 5, "Your own rule", ["The name must be `clean_` plus the field name.", "`ValidationError` shows the text under the field.", "Always return the cleaned value."]),
          ("analyzer/views.py", "def job_update", 8, "Edit an existing job", ["`instance=job` fills the form with old data.", "`save()` changes that row and does not add a new one."]),
          ("analyzer/views.py", "def job_delete", 7, "Delete safely", ["GET only shows the question.", "The row is removed only on POST."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/jobs/",
    build=["Add `clean_description` to `JobForm`.", "Write the `job_update` and `job_delete` views.", "Add both URLs.", "Create `confirm_delete.html`.", "Show messages in `base.html`."],
    expected=["Edit opens a filled form", "A green message appears after each change", "A short description shows an error"],
    mistakes=[("Editing creates a second job", "Pass `instance=job` to the form."),
              ("Field becomes empty after saving", "Your `clean_` method must return the value."),
              ("Deleting works from a plain link", "Only delete inside `if request.method == \"POST\"`.")],
    task=["Add an edit page for jobs.", "Add a delete page that asks for confirmation.", "Do not accept descriptions under 50 characters.", "Show a success message after each action."],
    done=["You can add, edit and delete a job", "A short description is refused with a clear message"],
    extra="Do not allow a job title that has only numbers.",
    quiz=[("What does CRUD mean?", "Create, Read, Update, Delete."),
          ("What does instance= do in a form?", "It connects the form to an existing row."),
          ("Why delete only with POST?", "So a simple link or a web crawler cannot delete data.")])
