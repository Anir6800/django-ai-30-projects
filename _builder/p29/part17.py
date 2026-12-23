from common import CHART_SCRIPTS, chart_card, chart_js, fill, lesson, nav, number_cards
from text import P, TEXT

T = "plantid/templates/plantid/"

def code(o):
    V = "plantid/views.py"
    o.write("plantid/services/stats.py", '''
"""Numbers for the dashboard."""
from django.db.models import Count, Max

from plantid.models import Identification


def dashboard_stats(user):
    results = Identification.objects.filter(leaf__owner=user)
    found = results.exclude(chosen_plant=None)
    rows = found.values("chosen_plant__name").annotate(total=Count("id")).order_by("-total")
    recent = results.annotate(best=Max("matches__score")).order_by("-id").select_related("leaf")
    recent = [result for result in recent[:10] if result.best][::-1]  # oldest first
    return {
        "photos": user.leaves.count(),
        "results": results.count(),
        "plants": len(rows),
        "plant_chart": {
            "labels": [row["chosen_plant__name"] for row in rows[:8]],
            "values": [row["total"] for row in rows[:8]],
        },
        "score_chart": {
            "labels": [str(result.leaf) for result in recent],
            "values": [result.best for result in recent],
        },
    }
''')
    o.replace(V, "import run_identification\n", "import run_identification\nfrom .services.stats import dashboard_stats\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "plantid/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.replace("plantid/urls.py", '''    path("history/", ''', '''    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", ''')
    o.write(T + "dashboard.html", '''
{% extends "plantid/base.html" %}
{% load static %}

{% block title %}Dashboard | Leaf Finder{% endblock %}

{% block content %}
<h1 class="h3">Dashboard</h1>
''' + number_cards([("Leaf photos", "{{ stats.photos }}"), ("Searches", "{{ stats.results }}"), ("Different plants you confirmed", "{{ stats.plants }}")]).replace("col-6 col-md-4", "col-md-4") + '''
{% if stats.results %}
<div class="row g-3">
''' + chart_card("Plants you confirmed", "plant-chart", "Bar chart of confirmed plants")
    + chart_card("Points of the closest plant in recent searches", "score-chart", "Line chart of points") + '''</div>
{{ stats.plant_chart|json_script:"plant-data" }}
{{ stats.score_chart|json_script:"score-data" }}
{% else %}
<p>No searches yet. <a href="{% url 'leaf_upload' %}">Upload your first leaf photo</a>.</p>
{% endif %}
{% endblock %}
''' + fill(CHART_SCRIPTS, P))
    chart_js(o, P, TEXT["color"], '''drawChart("plant-chart", "plant-data", "bar", {
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Times" } } },
});
drawChart("score-chart", "score-data", "line", {
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Points" } } },
});
''')
    nav(o, P, "Dashboard", "dashboard")

LESSON = lesson(
    title="Dashboard and charts",
    goal="Show all searches of a user with three numbers and two charts.",
    outcomes=["Count rows in groups", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("Count", "Counts the rows in each group, such as how often you confirmed Hibiscus."),
              ("Max", "Finds the biggest number, here the points of the closest plant."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("plantid/services/stats.py", "    found = ", 2, "Count plants in groups", ["`exclude` removes results without a choice.", "`values(...)` makes one group for each plant name.", "`-total` puts the biggest group first."]),
          ("plantid/templates/plantid/dashboard.html", "{{ stats.plant_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("plantid/static/plantid/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`type` is bar or line."])],
    open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Search with all four sample leaves and choose the plants."],
    expected=["Three cards show photos, searches and confirmed plants", "A bar chart shows the plants you confirmed", "A line chart shows the points of the closest plant"],
    mistakes=[("The first chart is empty", "Click This is my plant on some results first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show the number of photos and searches.", "Draw a bar chart of confirmed plants.", "Draw a line chart of the best points.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 searches", "A new user sees a message, not an error"],
    extra="Add a chart with the plant types you found: herb, shrub, tree and others.",
    quiz=[("What does annotate with Count do?", "It counts the rows in each group."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Which chart is better for change over time?", "A line chart.")])
