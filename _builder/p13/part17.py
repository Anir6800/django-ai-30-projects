from common import *


def code(o):
    dashboard(o, '''
"""Numbers for the dashboard."""
from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth

from expenses.models import CATEGORIES


def dashboard_stats(user):
    numbers = user.expenses.aggregate(count=Count("id"), total=Sum("amount"))
    months = list(user.expenses.annotate(month=TruncMonth("date")).values("month")
                  .annotate(total=Sum("amount")).order_by("month"))
    groups = list(user.expenses.values("category")
                  .annotate(total=Sum("amount")).order_by("-total"))
    names = dict(CATEGORIES)
    return {
        "count": numbers["count"],
        "total": numbers["total"] or 0,
        "average": numbers["total"] / len(months) if months else 0,
        "month_chart": {
            "labels": [f"{row['month']:%b %Y}" for row in months[-12:]],
            "values": [float(row["total"]) for row in months[-12:]],
        },
        "category_chart": {
            "labels": [names[row["category"]] for row in groups],
            "values": [float(row["total"]) for row in groups],
        },
    }
''', [("Expenses", "stats.count"), ("Spent in total (Rs.)", 'stats.total|floatformat:"0g"'), ("Average month (Rs.)", 'stats.average|floatformat:"0g"')],
        [("month", "Spending in each month", "Line chart of monthly spending", "line", '''{
  scales: { y: { min: 0, title: { display: true, text: "Rupees" } } },
}'''), ("category", "Spending in each category", "Bar chart of categories", "bar", '''{
  indexAxis: "y",
  scales: { x: { title: { display: true, text: "Rupees" } } },
}''')], '''<a href="{% url 'import_csv' %}">Import your first expenses</a>''')
    o.replace(T + "dashboard.html", "<p>No results yet.", "<p>No expenses yet.")


LESSON = lesson17(
    goal="Show the user's spending with three numbers and two charts.",
    outcomes=["Add up and group rows in the database", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    concepts=[("Aggregation", "Asking the database for a sum, average or count."),
              ("Group by", "`values` and `annotate` together give one total for each category."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("expenses/services/stats.py", "    numbers = ", 5, "Let the database calculate", ["`aggregate` gives one answer for all rows.", "`TruncMonth` turns every date into its month.", "`Sum` then gives one total for each month."]),
          (T + "dashboard.html", "{{ stats.month_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("expenses/static/expenses/dashboard.js", "function drawChart", 16, "Draw a chart", JS_NOTE)],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Import the sample file to see good charts."],
    expected=["Three cards show the count, the total and the average month", "A line chart shows four months", "Rent has the longest bar"],
    mistakes=[("Charts are empty", "Import some expenses with this account first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show the number of expenses, the total and the average month.", "Draw a line chart of all months.", "Draw a bar chart of all categories.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after the import", "A new user sees a message, not an error"],
    extra="Add a third chart with your 5 biggest expenses.",
    quiz=[("What does Sum do?", "It adds up all values of one column."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("What does TruncMonth do with 2026-11-16?", "It changes it to 2026-11-01.")])
code, LESSON = part(code, LESSON)
