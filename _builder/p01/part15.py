T = "analyzer/templates/analyzer/"

def code(o):
    M, V = "analyzer/models.py", "analyzer/views.py"
    o.append(M, '''

class Analysis(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="analyses"
    )
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE)
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField()
    matched = models.JSONField(default=list)
    missing = models.JSONField(default=list)
    extra = models.JSONField(default=list)
    advice = models.TextField(blank=True)
    advice_source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name_plural = "analyses"

    def __str__(self):
        return f"{self.job.title}: {self.score}%"
''')
    o.run("manage.py", "makemigrations", "analyzer", "-n", "analysis")
    o.write("analyzer/services/analysis.py", '''
"""Runs one full analysis and saves it."""
from analyzer.models import Analysis, Skill

from .ai import get_advice
from .matcher import compare


def run_analysis(user, resume, job):
    result = compare(resume.text, job.description, Skill.objects.all())
    advice, source = get_advice(job.title, result)
    return Analysis.objects.create(
        owner=user, resume=resume, job=job,
        advice=advice, advice_source=source, **result,
    )
''')
    o.replace(V, "import JobDescription, Resume, Skill\nfrom .services.ai import get_advice\nfrom .services.matcher import compare\n", "import Analysis, JobDescription, Resume\nfrom .services.analysis import run_analysis\n")
    o.replace(V, '''    context = {"form": form}
    if request.method == "POST" and form.is_valid():
        resume, job = form.cleaned_data["resume"], form.cleaned_data["job"]
        context["job"] = job
        result = compare(resume.text, job.description, Skill.objects.all())
        advice, source = get_advice(job.title, result)
        context["result"] = {**result, "advice": advice, "advice_source": source}
    return render(request, "analyzer/analyze.html", context)
''', '''    if request.method == "POST" and form.is_valid():
        analysis = run_analysis(request.user, **form.cleaned_data)
        return redirect("analysis_detail", pk=analysis.pk)
    return render(request, "analyzer/analyze.html", {"form": form})


@login_required
def analysis_list(request):
    analyses = request.user.analyses.select_related("job", "resume")
    return render(request, "analyzer/analysis_list.html", {"analyses": analyses})


@login_required
def analysis_detail(request, pk):
    analysis = get_object_or_404(Analysis, pk=pk, owner=request.user)
    return render(request, "analyzer/analysis_detail.html", {"result": analysis})


@login_required
def analysis_delete(request, pk):
    analysis = get_object_or_404(Analysis, pk=pk, owner=request.user)
    if request.method == "POST":
        analysis.delete()
        messages.success(request, "Analysis deleted.")
        return redirect("analysis_list")
    return render(request, "analyzer/confirm_delete.html", {"object": analysis})
''')
    o.replace("analyzer/urls.py", '''name="analyze"),
''', '''name="analyze"),
    path("history/", views.analysis_list, name="analysis_list"),
    path("history/<int:pk>/", views.analysis_detail, name="analysis_detail"),
    path("history/<int:pk>/delete/", views.analysis_delete, name="analysis_delete"),
''')
    o.write(T + "analyze.html", '''
{% extends "analyzer/base.html" %}

{% block title %}Analyze | Skill-Gap Analyzer{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-lg-6">
    <h1 class="h3">Analyze</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "analyzer/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find my skill gap</button>
    </form>
    <p class="mt-3">No resume yet? <a href="{% url 'resume_upload' %}">Upload one</a></p>
  </div>
</div>
{% endblock %}
''')
    o.write(T + "analysis_detail.html", '''
{% extends "analyzer/base.html" %}

{% block title %}Result | Skill-Gap Analyzer{% endblock %}

{% block content %}
<a href="{% url 'analysis_list' %}">Back to history</a>
<h1 class="h3 mt-3">{{ result.job }}</h1>
<p class="text-secondary">
  Resume: {{ result.resume.title }} | {{ result.created_at|date:"d M Y, h:i A" }}
</p>
{% include "analyzer/_result.html" %}
<a class="btn btn-outline-danger btn-sm mt-3" href="{% url 'analysis_delete' result.pk %}">Delete</a>
{% endblock %}
''')
    o.write(T + "analysis_list.html", '''
{% extends "analyzer/base.html" %}

{% block title %}History | Skill-Gap Analyzer{% endblock %}

{% block content %}
<h1 class="h3">My history</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Job</th><th>Resume</th><th>Score</th><th></th></tr></thead>
    <tbody>
      {% for analysis in analyses %}
      <tr>
        <td>{{ analysis.created_at|date:"d M Y" }}</td>
        <td>{{ analysis.job }}</td>
        <td>{{ analysis.resume.title }}</td>
        <td><strong>{{ analysis.score }}%</strong></td>
        <td><a href="{% url 'analysis_detail' analysis.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="5">No results yet. <a href="{% url 'analyze' %}">Start an analysis</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    o.replace(T + "base.html", '''">Analyze</a></li>
''', '''">Analyze</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'analysis_list' %}">History</a></li>
''')
    o.replace("analyzer/admin.py", "import JobDescription, Resume, Skill", "import Analysis, JobDescription, Resume, Skill")
    o.append("analyzer/admin.py", '''

@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ["job", "owner", "score", "advice_source", "created_at"]
''')

LESSON = dict(
    title="Save results and show history",
    goal="Save every analysis so students can open old results and see their progress.",
    outcomes=["Save lists with JSONField", "Move shared logic to a service", "Read related tables quickly"],
    analogy="A doctor does not only tell you the result. The report is kept in your file, so next month you can compare it.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("select_related", "Reads linked rows in one database query.")],
    code=[("analyzer/services/analysis.py", "def run_analysis", 7, "One function for the full job", ["Compare, get advice, save.", "`**result` fills score, matched, missing and extra."]),
          ("analyzer/views.py", "def analyze", 6, "A very short view", ["All the work is in the service.", "Redirect to the saved result."]),
          ("analyzer/views.py", "def analysis_list", 3, "Fast history", ["Only the user's own results are read.", "`select_related` avoids one extra query per row."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/analyze/",
    build=["Create the `Analysis` model and migrate.", "Write `services/analysis.py`.", "Make the `analyze` view save and redirect.", "Add list, detail and delete pages.", "Add History to the menu."],
    expected=["After Analyze you go to a saved result page", "History lists every result with its score", "Results are still there after you log in again"],
    mistakes=[("`no such table: analyzer_analysis`", "Run `makemigrations` and `migrate`."),
              ("Results of all users are visible", "Use `request.user.analyses`, not `Analysis.objects.all()`."),
              ("Deleting a resume also removes its results", "This is what `CASCADE` does. It is expected here.")],
    task=["Create an Analysis model that stores the score and skill lists.", "Save every analysis automatically.", "Create a history page and a result page.", "Allow the owner to delete a result."],
    done=["Two analyses appear in the history", "Another user cannot open your result"],
    extra="Show the change in score compared with the previous analysis of the same job.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("What does CASCADE mean?", "When the parent row is deleted, its linked rows are deleted too."),
          ("Why use select_related?", "To avoid a separate query for each row.")])
