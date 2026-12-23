from common import *


def code(o):
    dashboard(o, '''
"""Numbers for the dashboard."""
from collections import Counter


def dashboard_stats(user):
    rewrites = list(user.rewrites.select_related("draft"))
    recent = rewrites[:10][::-1]  # the last 10 results, oldest first
    counter = Counter(change["name"] for item in rewrites for change in item.changes)
    top = counter.most_common(7)
    total = counter.total()
    return {
        "count": len(rewrites),
        "changes": total,
        "average": round(total / len(rewrites), 1) if rewrites else 0,
        "change_chart": {
            "labels": [f"{r.created_at:%d %b}: {r.draft.title}" for r in recent],
            "values": [len(r.changes) for r in recent],
        },
        "rule_chart": {
            "labels": [name for name, _ in top],
            "values": [number for _, number in top],
        },
    }
''', [("Rewrites", "stats.count"), ("Changes in all texts", "stats.changes"), ("Changes per text", "stats.average")],
        [("change", "Changes in your last 10 texts", "Line chart of changes", "line", '''{
  scales: { y: { min: 0, ticks: { precision: 0 }, title: { display: true, text: "Changes" } }, x: { ticks: { display: false } } },
}'''), ("rule", "Rules used most often", "Bar chart of rules", "bar", '''{
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Times used" } } },
}''')], '''<a href="{% url 'rewrite_draft' %}">Rewrite your first draft</a>''')


LESSON = lesson17(
    goal="Show the student's most common mistakes with three numbers and two charts.",
    outcomes=["Count items with Counter", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    concepts=[("Counter", "A Python tool that counts how often each item appears."),
              ("json_script", "A safe way to give Python data to JavaScript."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("writer/services/stats.py", "rewrites = list", 5, "Calculate the numbers", ["`[:10]` takes the last 10 results and `[::-1]` turns the order around.", "`Counter` finds the rules used most often."]),
          (T + "dashboard.html", "{{ stats.change_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("writer/static/writer/dashboard.js", "function drawChart", 16, "Draw a chart", JS_NOTE)],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Rewrite all 6 samples to see good charts."],
    expected=["Three cards show rewrites, all changes and changes per text", "A line chart shows the changes in your last 10 texts", "A bar chart shows the rules used most often"],
    task=["Show total rewrites, total changes and the average.", "Draw a line chart of the last 10 rewrites.", "Draw a bar chart of the most common rules.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 rewrites", "A new user sees a message, not an error"],
    extra="Add a chart that shows how often each tone was used.",
    quiz=[("What does Counter do?", "It counts how often each item appears."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("What is a good sign in the line chart?", "Fewer changes over time. It means fewer mistakes.")])
code, LESSON = part(code, LESSON)
