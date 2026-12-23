from common import CHART_SCRIPTS, chart_card, chart_js, fill, lesson, nav, number_cards
from text import P, TEXT

T = "lostfound/templates/lostfound/"

def code(o):
    V = "lostfound/views.py"
    o.write("lostfound/services/stats.py", '''
"""Numbers for the dashboard."""
from django.db.models import Count

from lostfound.models import CATEGORIES, Claim, Item


def dashboard_stats(user):
    items = Item.objects.all()
    waiting = items.filter(returned=False)
    places = waiting.values("place__name").annotate(total=Count("id")).order_by("-total")[:6]
    by_category = dict(
        waiting.values_list("category").annotate(total=Count("id")).order_by("-total")
    )
    names = dict(CATEGORIES)
    return {
        "lost": waiting.filter(kind="lost").count(),
        "found": waiting.filter(kind="found").count(),
        "returned": items.filter(returned=True).count(),
        "claims": Claim.objects.filter(item__owner=user, status="pending").count(),
        "place_chart": {
            "labels": [row["place__name"] for row in places],
            "values": [row["total"] for row in places],
        },
        "category_chart": {
            "labels": [names[key] for key in by_category],
            "values": list(by_category.values()),
        },
    }
''')
    o.replace(V, "import find_matches\n", "import find_matches\nfrom .services.stats import dashboard_stats\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "lostfound/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.replace("lostfound/urls.py", '''    path("claims/", ''', '''    path("dashboard/", views.dashboard, name="dashboard"),
    path("claims/", ''')
    o.write(T + "dashboard.html", '''
{% extends "lostfound/base.html" %}
{% load static %}

{% block title %}Dashboard | Lost-and-Found{% endblock %}

{% block content %}
<h1 class="h3">Dashboard</h1>
''' + number_cards([("Still lost", "{{ stats.lost }}"), ("Found, waiting for owner", "{{ stats.found }}"),
                    ("Returned", "{{ stats.returned }}"), ("Claims to answer", "{{ stats.claims }}")]) + '''
{% if stats.lost or stats.found %}
<div class="row g-3">
''' + chart_card("Places with the most open reports", "place-chart", "Bar chart of places")
    + chart_card("Open reports by category", "category-chart", "Bar chart of categories") + '''</div>
{{ stats.place_chart|json_script:"place-data" }}
{{ stats.category_chart|json_script:"category-data" }}
{% else %}
<p>No open items. <a href="{% url 'item_create' %}">Report the first one</a>.</p>
{% endif %}
{% endblock %}
''' + fill(CHART_SCRIPTS, P))
    chart_js(o, P, TEXT["color"], '''const whole = { ticks: { precision: 0 }, title: { display: true, text: "Items" } };
drawChart("place-chart", "place-data", "bar", { indexAxis: "y", scales: { x: whole } });
drawChart("category-chart", "category-data", "bar", { scales: { y: whole } });
''')
    nav(o, P, "Dashboard", "dashboard")

LESSON = lesson(
    title="Dashboard and charts",
    goal="Show what is happening on campus with four numbers and two charts.",
    outcomes=["Count rows in groups", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("annotate", "Adds a calculated value to each group, such as the number of items per place."),
              ("Count", "Counts rows inside the database, which is faster than counting in Python."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("lostfound/services/stats.py", "    places = ", 4, "Count items in groups", ["`values` makes one group for each place.", "`order_by(\"-total\")` puts the biggest group first."]),
          ("lostfound/templates/lostfound/dashboard.html", "{{ stats.place_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("lostfound/static/lostfound/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "The box around the canvas has a fixed height."])],
    open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Add a Dashboard link to the menu."],
    expected=["Four cards show lost, found, returned and waiting claims", "One chart shows the places with the most reports", "The other chart shows the categories"],
    mistakes=[("Charts are empty", "Run `seed_demo` or report some items first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show the number of lost, found and returned items.", "Draw a bar chart of the places with the most reports.", "Draw a bar chart of the categories.", "Show a friendly message when there is no data."],
    done=["Both charts are visible with the sample data", "Marking an item as returned changes the numbers"],
    extra="Add a chart that shows how many items were reported in each of the last 7 days.",
    quiz=[("What does annotate with Count do?", "It counts the rows in each group."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("How can this dashboard help a college?", "It shows where things are lost most often, so staff can check those places.")])
