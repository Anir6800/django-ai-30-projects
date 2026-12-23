import kit
from kit import M, T, U, V
from text import K


def code(o):
    o = K.ops(o)
    o.append(M, '''

class Summary(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="summaries"
    )
    document = models.ForeignKey(Document, on_delete=models.CASCADE)
    length = models.CharField(max_length=10)
    points = models.JSONField(default=list)
    keywords = models.JSONField(default=list)
    questions = models.JSONField(default=list)
    source = models.CharField(max_length=10, default="demo")
    words_before = models.PositiveIntegerField()
    words_after = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name_plural = "summaries"

    def __str__(self):
        return f"Summary: {self.document.title}"

    @property
    def shorter(self):
        return percent_shorter(self.words_before, self.words_after)
''')
    o.replace(M, "from django.db.models import Q\n", "from django.db.models import Q\n\nfrom .services.summary import percent_shorter\n")
    o.run("manage.py", "makemigrations", "docs", "-n", "summary")
    o.write("docs/services/history.py", '''
"""Creates and saves a summary."""
from docs.models import Summary

from .ai import get_summary
from .summary import count_words


def create_summary(user, document, length, use_ai):
    result, source = get_summary(document.text, length, use_ai)
    return Summary.objects.create(
        owner=user, document=document, length=length, source=source,
        words_before=len(document.text.split()),
        words_after=count_words(result["points"]),
        **result,
    )
''')
    o.replace(V, "import Document\n", "import Document, Summary\n")
    o.replace(V, "from .services.ai import get_summary\nfrom .services.summary import LENGTHS, count_words, percent_shorter\n", "from .services.history import create_summary\nfrom .services.summary import LENGTHS\n")
    o.replace(V, '''    result, source = get_summary(document.text, length, use_ai)
    before, after = len(document.text.split()), count_words(result["points"])
    context = {
        "document": document,
        "summary": {
            **result, "length": length, "words_before": before, "words_after": after,
            "shorter": percent_shorter(before, after), "source": source,
        },
    }
    return render(request, "docs/document_summary.html", context)
''', '''    summary = create_summary(request.user, document, length, use_ai)
    return redirect("summary_detail", pk=summary.pk)
''')
    o.append(V, '''

@login_required
def summary_list(request):
    summaries = request.user.summaries.select_related("document")
    return render(request, "docs/summary_list.html", {"summaries": summaries})


@login_required
def summary_detail(request, pk):
    summary = get_object_or_404(Summary, pk=pk, owner=request.user)
    return render(request, "docs/summary_detail.html", {"summary": summary})


@login_required
def summary_delete(request, pk):
    summary = get_object_or_404(Summary, pk=pk, owner=request.user)
    if request.method == "POST":
        summary.delete()
        messages.success(request, "Summary deleted.")
        return redirect("summary_list")
    return render(request, "docs/confirm_delete.html", {"object": summary})
''')
    o.replace(U, '''name="document_summary"),
''', '''name="document_summary"),
    path("summaries/", views.summary_list, name="summary_list"),
    path("summaries/<int:pk>/", views.summary_detail, name="summary_detail"),
    path("summaries/<int:pk>/delete/", views.summary_delete, name="summary_delete"),
''')
    (o.root / "docs/templates/docs/document_summary.html").unlink()
    o.write(T + "summary_detail.html", '''
{% extends "docs/base.html" %}

{% block title %}Summary | Smart Summary{% endblock %}

{% block content %}
<a href="{% url 'summary_list' %}">Back to my summaries</a>
<h1 class="h3 mt-3">{{ summary }}</h1>
{% include "docs/_summary.html" %}
<a class="btn btn-outline-secondary btn-sm" href="{% url 'document_detail' summary.document_id %}">Open the document</a>
<a class="btn btn-outline-danger btn-sm" href="{% url 'summary_delete' summary.pk %}">Delete</a>
{% endblock %}
''')
    o.write(T + "summary_list.html", '''
{% extends "docs/base.html" %}

{% block title %}My summaries | Smart Summary{% endblock %}

{% block content %}
<h1 class="h3">My summaries</h1>
<div class="table-responsive">
  <table class="table align-middle bg-white">
    <thead><tr><th>Date</th><th>Document</th><th>Length</th><th>Words</th><th>Shorter</th><th></th></tr></thead>
    <tbody>
      {% for item in summaries %}
      <tr>
        <td>{{ item.created_at|date:"d M Y" }}</td>
        <td>{{ item.document.title }}</td>
        <td>{{ item.length|title }}</td>
        <td>{{ item.words_before }} to {{ item.words_after }}</td>
        <td><strong>{{ item.shorter }}%</strong></td>
        <td><a href="{% url 'summary_detail' item.pk %}">Open</a></td>
      </tr>
      {% empty %}
      <tr><td colspan="6">No summaries found. <a href="{% url 'document_list' %}">Choose a document</a></td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''')
    kit.nav_after(o, "Upload", "My summaries", "summary_list")
    o.replace("docs/admin.py", "import Category, Document", "import Category, Document, Summary")
    o.append("docs/admin.py", '''

@admin.register(Summary)
class SummaryAdmin(admin.ModelAdmin):
    list_display = ["document", "owner", "length", "source", "created_at"]
''')


LESSON = dict(
    title="Save summaries and history",
    goal="Save every summary with its numbers, so the user can open it again later.",
    outcomes=["Save lists with JSONField", "Put one full job in a service function", "Show and delete old results"],
    analogy="A photo shop keeps a copy of your order with a number and a date. You can ask for it again next month without taking the photo again.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Property", "A value that is calculated when you ask for it and is not saved.")],
    code=[("docs/services/history.py", "def create_summary", 8, "Make and save", ["The summary comes from Gemini or from our own code.", "`**result` fills points, keywords and questions."]),
          ("docs/views.py", "def document_summary", 7, "A short view", ["The service does the work.", "A redirect stops a second summary when the page is refreshed."]),
          ("docs/models.py", "    @property", 3, "Calculate when needed", ["`shorter` is used like a field in templates.", "It is always correct, because it is calculated from saved numbers."])],
    run=kit.RUN, open="http://127.0.0.1:8000/summaries/",
    build=["Create the `Summary` model and migrate.", "Write `services/history.py`.", "Change `document_summary` to save and redirect.", "Add list, detail and delete pages. Remove `document_summary.html`.", "Add My summaries to the menu."],
    expected=["Summarize opens a saved page with its own address", "My summaries shows the words before and after", "Another user cannot open your summary"],
    mistakes=[("`no such table: docs_summary`", "Run `makemigrations` and `migrate`."),
              ("`TypeError: unexpected keyword arguments`", "The names in the result and in the model must be the same."),
              ("Refresh makes a new summary", "Redirect after saving.")],
    task=["Create a Summary model with length, points, keywords and questions.", "Save the summary when the button is pressed.", "Create a My summaries page.", "Allow only the owner to open or delete a summary."],
    done=["Your summary is still there after you log in again", "Another user gets a 404 for your summary"],
    extra="Add a button that downloads the summary as a .txt file.",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why do we put the job in a service function?", "The page and the API can use the same code."),
          ("Is a property saved in the database?", "No. It is calculated each time.")])
