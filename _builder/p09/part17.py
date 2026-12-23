from common import *


def code(o):
    dashboard(o, '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg


def dashboard_stats(user):
    reports = user.reports.select_related("snippet")
    average = reports.aggregate(average=Avg("score"))["average"]
    recent = list(reports[:10])[::-1]  # the last 10 results, oldest first
    counter = Counter(item["name"] for report in reports for item in report.problems)
    top = counter.most_common(7)
    return {
        "count": reports.count(),
        "average": round(average or 0),
        "clean": reports.filter(score=100).count(),
        "score_chart": {
            "labels": [f"{r.created_at:%d %b}: {r.snippet.title}" for r in recent],
            "values": [r.score for r in recent],
        },
        "mistake_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
''', [("Reports", "stats.count"), ("Average health", "stats.average"), ("Reports with no problems", "stats.clean")],
        [("score", "Health of your last 10 reports", "Line chart of code health", "line", '''{
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Health" } }, x: { ticks: { display: false } } },
}'''), ("mistake", "Your most common mistakes", "Bar chart of common mistakes", "bar", '''{
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Times found" } } },
}''')], '''<a href="{% url 'check_snippet' %}">Check your first snippet</a>''')


LESSON = lesson17(
    goal="Show the student's progress with three numbers and two charts.",
    outcomes=["Calculate averages and counts", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    code=[("codehelper/services/stats.py", "reports = user", 5, "Calculate the numbers", ["`aggregate` does the maths in the database.", "`Counter` finds the mistakes that appear most often."]),
          (T + "dashboard.html", "{{ stats.score_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("codehelper/static/codehelper/dashboard.js", "function drawChart", 16, "Draw a chart", JS_NOTE)],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Check all 8 samples to see good charts."],
    expected=["Three cards show reports, average health and clean reports", "A line chart shows the health of your last 10 reports", "A bar chart shows your most common mistakes"],
    task=["Show total reports, average health and the number of clean reports.", "Draw a line chart of the last 10 scores.", "Draw a bar chart of the most common mistakes.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 reports", "A new user sees a message, not an error"],
    extra="Add a chart that counts errors, warnings and tips.",
    quiz=[("What does Avg do?", "It calculates the average in the database."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Which chart is better for progress over time?", "A line chart.")])
code, LESSON = part(code, LESSON)
