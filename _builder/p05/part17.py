from common import JS_SNIP, L17, charts, dashboard_page
from text import K


def code(o):
    o = K.ops(o)
    V = "recipes/views.py"
    o.write("recipes/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg


def dashboard_stats(user):
    searches = user.searches.all()
    average = searches.aggregate(value=Avg("best_score"))["value"] or 0
    recent = list(searches[:10])[::-1]  # the last 10 searches, oldest first
    # Look only at the best 3 recipes of each search. Those are worth shopping for.
    counter = Counter(
        name for search in searches
        for recipe in search.results[:3] for name in recipe["missing"]
    )
    top = counter.most_common(6)
    return {
        "count": searches.count(),
        "average": round(average),
        "ready": searches.filter(best_score=100).count(),
        "score_chart": {
            "labels": [f"{s.created_at:%d %b}: {s.ingredients[:30]}" for s in recent],
            "values": [s.best_score for s in recent],
        },
        "missing_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
''')
    o.replace(V, "import run_search\n", "import run_search\nfrom .services.stats import dashboard_stats\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "recipes/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.urls("kitchen", 'path("dashboard/", views.dashboard, name="dashboard")')
    dashboard_page(o, [("Searches", "{{ stats.count }}"), ("Average best match", "{{ stats.average }}%"), ("Times you had everything", "{{ stats.ready }}")],
        [("score", "Best match of your last 10 searches", "score_chart", "Line chart of best matches"), ("missing", "Ingredients you miss most often", "missing_chart", "Bar chart of missing ingredients")],
        "stats.count", '''<p>No searches yet. <a href="{% url 'find' %}">Find your first recipe</a>.</p>''')
    charts(o, '''
drawChart("score-chart", "score-data", "line", {
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Match %" } }, x: { ticks: { display: false } } },
});
drawChart("missing-chart", "missing-data", "bar", {
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Times missing" } } },
});
''')
    o.nav("Find", "dashboard", "Dashboard")


LESSON = K.lesson(L17,
    goal="Show how well the kitchen matches the recipes, with three numbers and two charts.",
    outcomes=["Calculate an average in the database", "Count missing ingredients", "Draw charts with Chart.js"],
    analogy="A shopkeeper looks at his notebook in the evening and sees what customers asked for but he did not have. Tomorrow he buys that first. Our chart does this for your kitchen.",
    code=[("recipes/services/stats.py", "searches = user", 9, "Calculate the numbers", ["`aggregate` does the maths in the database.", "`Counter` finds the food that is missing most often."]),
          ("recipes/templates/recipes/dashboard.html", "{{ stats.score_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          JS_SNIP],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Do 3 or more searches to see good charts."],
    expected=["Three cards show searches, average match and full matches", "A line chart shows your best matches", "A bar chart shows what to buy next"],
    task=["Show total searches, average best match and full matches.", "Draw a line chart of the last 10 searches.", "Draw a bar chart of the most common missing ingredients.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 searches", "A new user sees a message, not an error"],
    extra="Add a doughnut chart of recipes by diet.",
    quiz=[("What does Avg do?", "It calculates the average in the database."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Which ingredient should you buy first?", "The one that is missing most often in your best recipes.")])
