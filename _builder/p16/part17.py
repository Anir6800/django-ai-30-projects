from common import JS_SNIP, L17, charts, dashboard_page
from text import K


def code(o):
    o = K.ops(o)
    V = "outfits/views.py"
    o.write("outfits/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter


def dashboard_stats(user):
    plans = list(user.plans.select_related("city")[:20])
    scores = [plan.outfits[0]["score"] if plan.outfits else 0 for plan in plans]
    worn = Counter(
        item["name"] for plan in plans if plan.outfits for item in plan.outfits[0]["items"]
    ).most_common(6)
    return {
        "my_items": user.items.count(),
        "plans": user.plans.count(),
        "average": round(sum(scores) / len(scores)) if scores else 0,
        "score_chart": {
            "labels": [plan.city.name for plan in reversed(plans)],
            "values": scores[::-1],
        },
        "item_chart": {
            "labels": [name for name, _ in worn],
            "values": [total for _, total in worn],
        },
    }
''')
    o.replace(V, "from .services.make_plan import make_plan\n", "from .services.make_plan import make_plan\nfrom .services.stats import dashboard_stats\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "outfits/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.urls("item_delete", 'path("dashboard/", views.dashboard, name="dashboard")')
    dashboard_page(o, [("My own items", "{{ stats.my_items }}"), ("Plans made", "{{ stats.plans }}"), ("Average best score", "{{ stats.average }}%")],
        [("score", "Best score of your last plans", "score_chart", "Bar chart of scores by city"), ("item", "Clothes suggested most", "item_chart", "Bar chart of clothes")],
        "stats.plans", '''<p>No plans yet. <a href="{% url 'wear' %}">Make your first plan</a>.</p>''')
    charts(o, '''
drawChart("score-chart", "score-data", "bar", {
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Score (%)" } } },
});
drawChart("item-chart", "item-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Plans" } } },
});
''')
    o.nav("What to wear", "dashboard", "Dashboard")


LESSON = K.lesson(L17,
    goal="Show the user's plans with three numbers and two charts.",
    outcomes=["Calculate an average in Python", "Count the clothes that are suggested most", "Draw charts with Chart.js"],
    analogy="A shopkeeper looks at one page each evening: how many customers came and which shirt sold most. Our dashboard is that page for your wardrobe.",
    code=[("outfits/services/stats.py", "plans = list", 5, "Calculate the numbers", ["We use only the last 20 plans.", "`Counter` counts every item of the best outfits.", "A plan without outfits counts as 0."]),
          ("outfits/templates/outfits/dashboard.html", "{{ stats.score_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          JS_SNIP],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Make 3 or more plans to see good charts."],
    expected=["Three cards show own items, plans and average score", "One chart shows the best score of each plan", "One chart shows the clothes suggested most"],
    task=["Show the number of own items, plans and the average score.", "Draw a bar chart of the best scores.", "Draw a bar chart of the clothes suggested most.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 plans", "A new user sees a message, not an error"],
    extra="Add a chart that shows how many plans you made for each occasion.",
    quiz=[("What does Counter do?", "It counts how often each item appears."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Why does the score axis go from 0 to 100?", "So a small difference does not look big.")])
