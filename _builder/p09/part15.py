from common import *


def code(o):
    o.append(M, '''

class Report(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports"
    )
    snippet = models.ForeignKey(Snippet, on_delete=models.CASCADE)
    code = models.TextField()  # a copy, so line numbers stay correct after an edit
    score = models.PositiveSmallIntegerField()
    problems = models.JSONField(default=list)
    explanation = models.TextField(blank=True)
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.snippet.title}: {self.score}/100"
''')
    o.run("manage.py", "makemigrations", APP, "-n", "report")
    o.write("codehelper/services/reports.py", '''
"""Runs one full check and saves it. The code itself is never run."""
from codehelper.models import Report

from .ai import get_explanation
from .checker import check_code, health_score


def run_report(user, snippet):
    tree, problems = check_code(snippet.code)
    explanation, source = get_explanation(snippet.code, tree, problems)
    return Report.objects.create(
        owner=user, snippet=snippet, code=snippet.code,
        score=health_score(problems), problems=problems,
        explanation=explanation, source=source,
    )
''')
    text = (o.root / V).read_text(); i = text.index('    context = {"form": form}\n    if request'); end = '    return render(request, "codehelper/check.html", context)\n'
    j = text.index(end) + len(end)
    o.replace(V, text[i:j], '''    if request.method == "POST" and form.is_valid():
        report = run_report(request.user, form.cleaned_data["snippet"])
        return redirect("report_detail", pk=report.pk)
    return render(request, "codehelper/check.html", {"form": form})
''')
    o.replace(V, "import Snippet\nfrom .services.ai import get_explanation\nfrom .services.checker import check_code, health_score\n", "import Report, Snippet\nfrom .services.reports import run_report\n")
    o.write(T + "check.html", page("Check", '''
<div class="row justify-content-center">
  <div class="col-lg-6">
    <h1 class="h3">Check code</h1>
    <form method="post" class="card card-body">
      {% csrf_token %}
      {% include "codehelper/_fields.html" %}
      <button class="btn btn-brand" type="submit">Find mistakes</button>
    </form>
    <p class="mt-3">New code? <a href="{% url 'snippet_create' %}">Add a snippet</a></p>
  </div>
</div>'''))
    history(o, ["Snippet", "Problems", "Health"], ["{{ report.snippet.title }}", "{{ report.problems|length }}", "<strong>{{ report.score }}</strong>"],
            '''<a href="{% url 'check_snippet' %}">Check a snippet</a>''', "Check", related='"snippet"', detail_title='''
<h1 class="h3 mt-3">{{ result.snippet.title }}</h1>
<p class="text-secondary">Checked on {{ result.created_at|date:"d M Y, h:i A" }}</p>''')
    o.append(T + "report_detail.html", '''
{% block scripts %}{% include "codehelper/_codemirror.html" %}{% endblock %}
''')
    o.replace(A, "import Snippet\n", "import Report, Snippet\n")
    o.append(A, '''

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["snippet", "owner", "score", "source", "created_at"]
''')


LESSON = dict(
    title="Save reports and show history",
    goal="Save every check so students can open old reports and see how their code improves.",
    outcomes=["Save lists with JSONField", "Move shared logic to a service", "Read related tables quickly"],
    analogy="A doctor does not only tell you the result. The report is kept in your file, so next month you can compare it.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Copy of data", "The report keeps its own copy of the code, so old line numbers stay correct.")],
    code=[("codehelper/services/reports.py", "def run_report", 8, "One function for the full job", ["Check, explain, save.", "The problems are saved as a JSON list."]),
          (V, "def check_snippet", 6, "A very short view", ["All the work is in the service.", "Redirect to the saved report."]),
          (V, "def report_list", 3, "Fast history", ["Only the user's own reports are read.", "`select_related` avoids one extra query per row."])],
    run=RUN, open=URL + "check/",
    build=["Create the `Report` model and migrate.", "Write `services/reports.py`.", "Make the `check_snippet` view save and redirect.", "Add list, detail and delete pages.", "Add History to the menu."],
    expected=["After a check you go to a saved report page", "History lists every report with its health score", "Reports are still there after you log in again"],
    mistakes=[("`no such table: codehelper_report`", "Run `makemigrations` and `migrate`."),
              ("Reports of all users are visible", "Use `request.user.reports`, not `Report.objects.all()`."),
              ("Deleting a snippet also removes its reports", "This is what `CASCADE` does. It is expected here.")],
    task=["Create a Report model that stores the code, score and problems.", "Save every check automatically.", "Create a history page and a report page.", "Allow the owner to delete a report."],
    done=["Two reports appear in the history", "Another user cannot open your report"],
    extra="Show the change in health compared with the previous report of the same snippet.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why do we save a copy of the code?", "The snippet can change later, but the report must match its line numbers."),
          ("Why use select_related?", "To avoid a separate query for each row.")])
code, LESSON = part(code, LESSON)
