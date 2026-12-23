import kit
from kit import M, T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.append(M, '''

class Report(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports"
    )
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    points = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    pieces = models.JSONField(default=list, help_text="The story, cut at every sign")
    counts = models.JSONField(default=dict, help_text="Number of signs of each kind")
    rate = models.FloatField(help_text="Signs in every 100 words")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Report: {self.article.title}"

    @property
    def sign_count(self):
        return sum(self.counts.values())

    @property
    def level(self):
        return signs.level(self.rate)

    @property
    def rows(self):
        return signs.explain(self.pieces)
''')
    o.replace(M, "from django.db.models import Q\n", "from django.db.models import Q\n\nfrom .services import signs\n")
    o.run("manage.py", "makemigrations", "news", "-n", "report")
    o.write("news/services/reports.py", '''
"""Checks a story and saves the report."""
from news.models import Report

from . import signs
from .ai import get_summary


def create_report(user, article, use_ai):
    points, source = get_summary(article.text, use_ai)
    pieces = signs.split_signs(article.text)
    found = [piece for piece in pieces if piece["kind"]]
    return Report.objects.create(
        owner=user, article=article, points=points, source=source, pieces=pieces,
        counts=signs.count_kinds(found),
        rate=signs.signs_per_100_words(len(found), article.text),
    )
''')
    o.replace(V, "import Article\n", "import Article, Report\n")
    o.replace(V, "from .services import signs\nfrom .services.ai import get_summary\n", "from .services.reports import create_report\n")
    s = (o.root / "news/views.py").read_text()
    a = s.index("    # A checkbox is sent only when it is ticked.")
    b = s.index('    return render(request, "news/article_check.html", context)\n') + len('    return render(request, "news/article_check.html", context)\n')
    o.replace(V, s[a:b], '''    # A checkbox is sent only when it is ticked.
    report = create_report(request.user, article, use_ai="use_ai" in request.POST)
    return redirect("report_detail", pk=report.pk)
''')
    o.append(V, '''

@login_required
def report_list(request):
    reports = request.user.reports.select_related("article")
    return render(request, "news/report_list.html", {"reports": reports})


@login_required
def report_detail(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    return render(request, "news/report_detail.html", {"report": report})


@login_required
def report_delete(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    if request.method == "POST":
        report.delete()
        messages.success(request, "Report deleted.")
        return redirect("report_list")
    return render(request, "news/confirm_delete.html", {"object": report})
''')
    o.replace(U, '''name="article_check"),
''', '''name="article_check"),
    path("reports/", views.report_list, name="report_list"),
    path("reports/<int:pk>/", views.report_detail, name="report_detail"),
    path("reports/<int:pk>/delete/", views.report_delete, name="report_delete"),
''')
    (o.root / "news/templates/news/article_check.html").unlink()
    o.write(T + "report_detail.html", '''
{% extends "news/base.html" %}

{% block title %}Report | Fair Reader{% endblock %}

{% block content %}
<a href="{% url 'report_list' %}">Back to my reports</a>
<h1 class="h3 mt-3">{{ report.article.title }}</h1>
<p class="text-secondary">{{ report.article.source_name }} | Checked {{ report.created_at|date:"d M Y" }}</p>
{% include "news/_report.html" %}
<a class="btn btn-outline-secondary btn-sm" href="{% url 'article_detail' report.article_id %}">Open the article</a>
<a class="btn btn-outline-danger btn-sm" href="{% url 'report_delete' report.pk %}">Delete</a>
{% endblock %}
''')
    o.write(T + "report_list.html", '''
{% extends "news/base.html" %}

{% block title %}My reports | Fair Reader{% endblock %}

{% block content %}
<h1 class="h3">My reports</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Article</th><th>Signs</th><th>In 100 words</th><th>Level</th><th></th></tr></thead>
    <tbody>
      {% for item in reports %}
      <tr>
        <td>{{ item.created_at|date:"d M Y" }}</td>
        <td>{{ item.article.title }}</td>
        <td>{{ item.sign_count }}</td>
        <td>{{ item.rate }}</td>
        <td><strong>{{ item.level }}</strong></td>
        <td><a href="{% url 'report_detail' item.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="6">No reports found. <a href="{% url 'article_list' %}">Choose an article</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    kit.nav_after(o, "Import RSS", "My reports", "report_list")
    o.replace("news/admin.py", "import Article, Category", "import Article, Category, Report")
    o.append("news/admin.py", '''

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["article", "owner", "rate", "source", "created_at"]
''')


LESSON = dict(
    title="Save reports and history",
    goal="Save every report, so the user can compare stories and open old results.",
    outcomes=["Save lists and dictionaries with JSONField", "Put one full job in a service function", "Show and delete old reports"],
    analogy="A doctor writes each visit in your file. Next time, the doctor compares the new numbers with the old ones. My reports is such a file for the stories you read.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Snapshot", "A saved copy. The report does not change when the article is edited later.")],
    code=[("news/services/reports.py", "def create_report", 9, "Check and save", ["The summary comes from Gemini or from our own code.", "The signs always come from our own word lists.", "`pieces` is a snapshot of the marked story."]),
          ("news/views.py", "def article_check", 5, "A short view", ["The service does the work.", "A redirect stops a second report when the page is refreshed."]),
          ("news/models.py", "    @property", 3, "Calculate when needed", ["`sign_count` is used like a field in templates.", "It adds the numbers of all four kinds."])],
    run=kit.RUN, open="http://127.0.0.1:8000/reports/",
    build=["Create the `Report` model and migrate.", "Write `services/reports.py`.", "Change `article_check` to save and redirect.", "Add list, detail and delete pages. Remove `article_check.html`.", "Add My reports to the menu."],
    expected=["Check this story opens a saved report", "My reports shows signs in every 100 words", "Another user cannot open your report"],
    mistakes=[("`no such table: news_report`", "Run `makemigrations` and `migrate`."),
              ("`405 Method Not Allowed`", "Check this story must be a POST form, not a link."),
              ("Refresh makes a new report", "Redirect after saving.")],
    task=["Create a Report model with points, pieces, counts and rate.", "Save the report when the button is pressed.", "Create a My reports page.", "Allow only the owner to open or delete a report."],
    done=["Your report is still there after you log in again", "Another user gets a 404 for your report"],
    extra="Add a page that shows two reports side by side.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why do we save a snapshot?", "The article can change, but the old report must stay correct."),
          ("Is a property saved in the database?", "No. It is calculated each time.")])
