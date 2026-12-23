import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.dashboard(o, '''
"""Numbers for the dashboard."""
from collections import Counter
from datetime import timedelta

from django.utils import timezone

from pets.models import CareLog, Kind, Reminder

DAYS = 14


def dashboard_stats(user):
    now = timezone.now()
    first_day = timezone.localdate() - timedelta(days=DAYS - 1)
    days = [first_day + timedelta(days=number) for number in range(DAYS)]
    logs = CareLog.objects.filter(pet__owner=user, done_at__date__gte=first_day)
    by_day = Counter(timezone.localtime(log.done_at).date() for log in logs)
    by_kind = Counter(log.kind for log in logs)
    waiting = Reminder.objects.filter(pet__owner=user, done=False)
    return {
        "pets": user.pets.count(),
        "overdue": waiting.filter(due_at__lt=now).count(),
        "done": len(logs),
        "day_chart": {
            "labels": [f"{day:%d %b}" for day in days],
            "values": [by_day[day] for day in days],
        },
        "kind_chart": {
            "labels": Kind.labels,
            "values": [by_kind[value] for value in Kind.values],
        },
    }
''', [("My pets", "{{ stats.pets }}"), ("Overdue now", "{{ stats.overdue }}"), ("Done in 14 days", "{{ stats.done }}")],
    [("day", "day_chart", "Work done on each day", "Bar chart of finished work for each of the last 14 days"),
     ("kind", "kind_chart", "What kind of work?", "Bar chart of finished work by kind")], '''
drawChart("day-chart", "day-data", "bar", {
  scales: { y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Jobs done" } } },
});
drawChart("kind-chart", "kind-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Jobs done" } } },
});
''', '''<p>No finished work in the last 14 days. Mark a <a href="{% url 'reminder_list' %}">reminder</a> as done to see charts.</p>''', has="stats.done")
    o.replace("pets/views.py", "from .services.tips import", "from .services.stats import dashboard_stats\nfrom .services.tips import")
    o.menu("History", "dashboard", "Dashboard")

LESSON = k.t(dict(
    title="Dashboard and charts",
    goal="Show how well you care for your pets with numbers and charts.",
    outcomes=["Count rows for each day", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("Counter", "A Python tool that counts how often each item appears."),
              ("Empty days", "A day without work must still be in the chart, with the value 0."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("pets/services/stats.py", "    first_day = ", 5, "Count the work of 14 days", ["`days` has all 14 days, also the empty ones.", "`Counter` returns 0 for a day without work."]),
          ("pets/templates/pets/dashboard.html", "{{ stats.day_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("pets/static/pets/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`options` changes the direction and the titles."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Mark 3 or more reminders as done to see good charts."],
    expected=["Three cards show pets, overdue work and finished work", "One chart shows the last 14 days", "One chart shows the kinds of work"],
    mistakes=[("Charts are empty", "Mark a reminder as done first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("Work done at night is on the wrong day", "Use `timezone.localtime` before you take the date.")],
    task=["Show the number of pets, overdue work and finished work.", "Draw a bar chart for the last 14 days.", "Draw a bar chart for the kinds of work.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after one finished job", "A new user sees a message, not an error"],
    extra="Add a filter to see the charts of only one pet.",
    quiz=[("What does Counter return for a missing key?", "0"),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Why do we show days with 0 jobs?", "Without them, the chart hides the days when we forgot the work.")]))
