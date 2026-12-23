from common import CHART_SCRIPTS, chart_card, chart_js, fill, lesson, nav, number_cards
from text import P, TEXT

T = "plantcare/templates/plantcare/"

def code(o):
    V = "plantcare/views.py"
    o.write("plantcare/services/stats.py", '''
"""Numbers for the dashboard."""
from django.db.models import Count

from plantcare.models import Checkup


def dashboard_stats(user):
    checkups = Checkup.objects.filter(leaf__owner=user).select_related("leaf__crop")
    rows = checkups.values("sign").annotate(total=Count("id")).order_by("-total")
    names = dict(Checkup.RESULTS)
    recent = [checkup for checkup in checkups[:10] if checkup.shares][::-1]  # oldest first
    return {
        "photos": user.leaves.count(),
        "checkups": checkups.count(),
        "with_sign": checkups.filter(sign__in=["brown", "yellow", "white"]).count(),
        "sign_chart": {
            "labels": [names[row["sign"]] for row in rows],
            "values": [row["total"] for row in rows],
        },
        "green_chart": {
            "labels": [f"{c.created_at:%d %b}: {c.leaf}" for c in recent],
            "values": [c.shares["green"] for c in recent],
        },
    }
''')
    o.replace(V, "import run_checkup\n", "import run_checkup\nfrom .services.stats import dashboard_stats\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "plantcare/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.replace("plantcare/urls.py", '''    path("history/", ''', '''    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", ''')
    o.write(T + "dashboard.html", '''
{% extends "plantcare/base.html" %}
{% load static %}

{% block title %}Dashboard | Plant Doctor{% endblock %}

{% block content %}
<h1 class="h3">Dashboard</h1>
''' + number_cards([("Leaf photos", "{{ stats.photos }}"), ("Checks", "{{ stats.checkups }}"), ("With a colour sign", "{{ stats.with_sign }}")]).replace("col-6 col-md-4", "col-md-4") + '''
{% if stats.checkups %}
<div class="row g-3">
''' + chart_card("Results of all your checks", "sign-chart", "Bar chart of results")
    + chart_card("Green part of the leaf in recent checks", "green-chart", "Line chart of green share") + '''</div>
{{ stats.sign_chart|json_script:"sign-data" }}
{{ stats.green_chart|json_script:"green-data" }}
{% else %}
<p>No checks yet. <a href="{% url 'leaf_upload' %}">Upload your first leaf photo</a>.</p>
{% endif %}
{% endblock %}
''' + fill(CHART_SCRIPTS, P))
    chart_js(o, P, TEXT["color"], '''drawChart("sign-chart", "sign-data", "bar", {
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Checks" } } },
});
drawChart("green-chart", "green-data", "line", {
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Green %" } }, x: { ticks: { display: false } } },
});
''')
    nav(o, P, "Dashboard", "dashboard")

LESSON = lesson(
    title="Dashboard and charts",
    goal="Show all checks of a user with three numbers and two charts.",
    outcomes=["Count rows in groups", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("annotate", "Adds a calculated value to each group, such as the number of checks per result."),
              ("Slice", "`checkups[:10]` reads only the ten newest rows."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("plantcare/services/stats.py", "    checkups = ", 4, "Count results in groups", ["`values(\"sign\")` makes one group for each result.", "`-total` puts the biggest group first.", "`[::-1]` turns the list around, so the chart goes from old to new."]),
          ("plantcare/templates/plantcare/dashboard.html", "{{ stats.sign_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("plantcare/static/plantcare/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`type` is bar or line."])],
    open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Check all four sample leaves to see good charts."],
    expected=["Three cards show photos, checks and checks with a sign", "A bar chart shows how often each result appeared", "A line chart shows how green the recent leaves were"],
    mistakes=[("Charts are empty", "Check some leaves first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show the number of photos and checks.", "Draw a bar chart of the results.", "Draw a line chart of the green share.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 checks", "A new user sees a message, not an error"],
    extra="Add a filter so the line chart shows only one crop.",
    quiz=[("What does annotate with Count do?", "It counts the rows in each group."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Which chart is better for change over time?", "A line chart.")])
LESSON["code"][0] = ("plantcare/services/stats.py", "    checkups = ", 4, "Count results in groups", ["`values(\"sign\")` makes one group for each result.", "`[::-1]` turns the list around, so the chart goes from old to new."])
