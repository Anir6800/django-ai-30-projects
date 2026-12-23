from common import *


def code(o):
    o.append(M, '''

class Report(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports"
    )
    month = models.DateField()  # always the first day of the month
    data = models.JSONField()
    tips = models.TextField()
    source = models.CharField(max_length=10, default="demo")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Report for {self.month:%B %Y}"
''')
    o.run("manage.py", "makemigrations", APP, "-n", "report")
    o.write("expenses/services/reports.py", '''
"""Makes one monthly report and saves it."""
from expenses.models import Report

from .ai import saving_tips
from .insights import month_insights


def run_report(user, month):
    data = month_insights(user, month)
    tips, source = saving_tips(data)
    return Report.objects.create(
        owner=user, month=month, data=data, tips=tips, source=source,
    )
''')
    o.replace(V, '''        result = {"data": month_insights(request.user, form.cleaned_data["month"])}
        if request.method == "POST":
            result["tips"], result["source"] = saving_tips(result["data"])
        context["result"] = result
''', '''        month = form.cleaned_data["month"]
        if request.method == "POST":
            report = run_report(request.user, month)
            return redirect("report_detail", pk=report.pk)
        context["result"] = {"data": month_insights(request.user, month)}
''')
    o.replace(V, "from .services.ai import saving_tips\n", "")
    o.replace(V, "import month_insights\n", "import month_insights\nfrom .services.reports import run_report\n")
    o.replace(V, "import Expense\n", "import Expense, Report\n")
    o.replace(T + "insights.html", '''      {% if not result.tips %}
      <form method="post">''', '''      <form method="post">''')
    o.replace(T + "insights.html", '''type="submit">Get saving tips</button>
      </form>
      {% endif %}
''', '''type="submit">Save report with tips</button>
      </form>
''')
    history(o, ["Month", "Spent", "Budget"], ["{{ report.data.label }}", '''Rs. {{ report.data.total|floatformat:"0g" }}''',
            "{% if report.data.over_budget %}<span class=\"badge text-bg-danger\">Over budget</span>{% else %}No limit crossed{% endif %}"],
            '''<a href="{% url 'insights' %}">Make a report</a>''', "Insights", detail_title='''
<h1 class="h3 mt-3">{{ result }}</h1>
<p class="text-secondary">Saved on {{ result.created_at|date:"d M Y, h:i A" }}</p>''')
    o.replace(A, "import Expense\n", "import Budget, Expense, Report\n")
    o.append(A, '''

@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ["owner", "category", "amount"]


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["month", "owner", "source", "created_at"]
''')


LESSON = dict(
    title="Save monthly reports",
    goal="Save a report with its tips, so users can look back at old months.",
    outcomes=["Save a dictionary with JSONField", "Move shared logic to a service", "Build a history page"],
    analogy="A school report card is a picture of one term. Later marks do not change the old card. Our saved report also stays the same when you edit an expense.",
    concepts=[("JSONField", "One column that can keep a Python list or dictionary."),
              ("Service function", "One function that does the full job, used by pages and later by the API."),
              ("Snapshot", "A copy of the numbers at one moment. It does not change later.")],
    code=[(M, "class Report", 9, "What we save", ["`data` keeps all numbers of the month.", "`month` is always day 1, so it is easy to compare."]),
          ("expenses/services/reports.py", "def run_report", 6, "One function for the full job", ["Calculate, get tips, save."]),
          (V, "def insights", 11, "Show or save", ["GET only shows the numbers.", "POST saves a report and opens it."])],
    run=RUN, open=URL + "insights/",
    build=["Create the `Report` model and migrate.", "Write `services/reports.py`.", "Save a report in the `insights` view on POST.", "Add list, detail and delete pages.", "Add a History link to the menu."],
    expected=["Save report with tips opens a saved report", "History lists the month, the total and the budget result", "An old report does not change when you edit an expense"],
    mistakes=[("`no such table: expenses_report`", "Run `makemigrations` and `migrate`."),
              ("Reports of all users are visible", "Use `request.user.reports`, not `Report.objects.all()`."),
              ("`Object of type Decimal is not JSON serializable`", "Use `float` for money before you save it as JSON.")],
    task=["Create a Report model with month, data and tips.", "Save a report with one click.", "Create a history page and a report page.", "Allow the owner to delete a report."],
    done=["Two reports appear in the history", "Another user cannot open your report"],
    extra="Add a print button to the report page. JavaScript has window.print().",
    quiz=[("What can a JSONField store?", "Lists, dictionaries, numbers and text."),
          ("Why do we save the numbers and not calculate them again?", "The report must show the numbers from the day it was made."),
          ("Why is the work in a service and not in the view?", "The API can use the same function later.")])
code, LESSON = part(code, LESSON)
