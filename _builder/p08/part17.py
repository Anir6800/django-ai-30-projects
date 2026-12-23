import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.dashboard(o, '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Sum

from travel.models import Plan


def dashboard_stats(user):
    plans = Plan.objects.filter(trip__owner=user).select_related("trip")
    totals = plans.aggregate(average=Avg("total_cost"), km=Sum("total_km"))
    recent = list(plans[:10])[::-1]  # the last 10 plans, oldest first
    kinds = Counter(stop["interest"] for plan in plans for stop in plan.stops).most_common()
    return {
        "count": plans.count(),
        "average": round(totals["average"] or 0),
        "km": round(totals["km"] or 0, 1),
        "cost_chart": {
            "labels": [f"{plan.trip.city} {plan.trip.date:%d %b}" for plan in recent],
            "values": [plan.total_cost for plan in recent],
        },
        "interest_chart": {
            "labels": [name for name, _ in kinds],
            "values": [total for _, total in kinds],
        },
    }
''', [("Plans", "{{ stats.count }}"), ("Average cost of a day", "Rs {{ stats.average }}"), ("Total distance", "{{ stats.km }} km")],
    [("cost", "cost_chart", "Cost of your last 10 plans", "Bar chart of plan costs"),
     ("interest", "interest_chart", "Stops by interest", "Bar chart of stops for each interest")], '''
drawChart("cost-chart", "cost-data", "bar", {
  scales: { y: { beginAtZero: true, title: { display: true, text: "Rupees" } } },
});
drawChart("interest-chart", "interest-data", "bar", {
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Stops" } } },
});
''', '''<p>No plans yet. <a href="{% url 'trip_create' %}">Plan your first trip</a>.</p>''')
    o.replace("travel/views.py", "import save_plan\n", "import save_plan\nfrom .services.stats import dashboard_stats\n")
    o.menu("My plans", "dashboard", "Dashboard")

LESSON = k.t(dict(
    title="Dashboard and charts",
    goal="Show the user's travel plans with three numbers and two charts.",
    outcomes=["Calculate totals and averages", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("Aggregation", "Asking the database for an average, maximum or total."),
              ("Counter", "A Python tool that counts how often each item appears."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("travel/services/stats.py", "plans = Plan", 4, "Calculate the numbers", ["`aggregate` does the maths in the database.", "`Counter` counts the stops of each interest."]),
          ("travel/templates/travel/dashboard.html", "{{ stats.cost_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("travel/static/travel/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`options` changes the direction and the titles."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Make 3 or more plans to see good charts."],
    expected=["Three cards show plans, average cost and distance", "One chart shows the cost of each plan", "One chart shows which interests you visit most"],
    mistakes=[("Charts are empty", "Make some plans first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show total plans, average cost and total distance.", "Draw a bar chart of the last 10 plan costs.", "Draw a bar chart of stops by interest.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 plans", "A new user sees a message, not an error"],
    extra="Add a card that shows the cheapest plan.",
    quiz=[("What does Avg do?", "It calculates the average in the database."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Why is the second chart horizontal?", "Long names are easier to read beside the bars.")]))
