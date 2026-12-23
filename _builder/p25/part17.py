from common import JS_SNIP, L17, charts, dashboard_page
from text import K


def code(o):
    o = K.ops(o)
    V = "notebook/views.py"
    o.write("notebook/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from notebook.models import ShoppingItem

from .shopping import word_key


def chart(pairs):
    return {"labels": [name for name, _ in pairs], "values": [total for _, total in pairs]}


def dashboard_stats(user):
    meals = user.planned_meals.select_related("recipe")
    dishes = Counter(meal.recipe.title for meal in meals)
    items = ShoppingItem.objects.filter(shopping_list__owner=user)
    names = {word_key(item.name): item.name for item in items}
    foods = Counter(word_key(item.name) for item in items)
    total, bought = items.count(), items.filter(done=True).count()
    return {
        "recipes": user.recipes.count(),
        "meals": meals.count(),
        "bought": round(100 * bought / total) if total else 0,
        "dish_chart": chart(dishes.most_common(6)),
        "food_chart": chart([(names[key], n) for key, n in foods.most_common(6)]),
    }
''')
    o.replace(V, "import save_list, save_ticks\n", "import save_list, save_ticks\nfrom .services.stats import dashboard_stats\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "notebook/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.urls("recipe_ingredients", 'path("dashboard/", views.dashboard, name="dashboard")')
    dashboard_page(o, [("My own recipes", "{{ stats.recipes }}"), ("Planned meals", "{{ stats.meals }}"), ("Shopping items bought", "{{ stats.bought }}%")],
        [("dish", "Dishes you plan most often", "dish_chart", "Bar chart of planned dishes"), ("food", "Foods on most of your lists", "food_chart", "Bar chart of foods on shopping lists")],
        "stats.meals", '''<p>No meals yet. <a href="{% url 'plan' %}">Plan your first meal</a>.</p>''')
    charts(o, '''
const options = { indexAxis: "y", scales: { x: { beginAtZero: true, ticks: { precision: 0 } } } };
drawChart("dish-chart", "dish-data", "bar", options);
drawChart("food-chart", "food-data", "bar", options);
''')
    o.nav("Shopping", "dashboard", "Dashboard")


LESSON = K.lesson(L17,
    goal="Show favourite dishes and the most used foods with three numbers and two charts.",
    outcomes=["Count rows in linked tables", "Find the most common items", "Draw charts with Chart.js"],
    analogy="At the end of the month a family looks at the milk diary and the grocery bills. One look shows what the family eats most. Our dashboard is that one look.",
    code=[("notebook/services/stats.py", "meals = user", 6, "Count dishes and foods", ["`Counter` counts how often each dish is planned.", "`shopping_list__owner` follows the link to the owner."]),
          ("notebook/templates/notebook/dashboard.html", "{{ stats.dish_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          JS_SNIP],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Plan some meals and save a list to see good charts."],
    expected=["Three cards show recipes, planned meals and bought items", "One chart shows the dishes you plan most", "One chart shows the foods on most lists"],
    task=["Show own recipes, planned meals and bought items in percent.", "Draw a bar chart of the most planned dishes.", "Draw a bar chart of the foods on most lists.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after you save a list", "A new user sees a message, not an error"],
    extra="Add a chart of planned meals by breakfast, lunch, snack and dinner.",
    quiz=[("What does Counter do?", "It counts how often each item appears."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Why do we check total before dividing?", "Dividing by zero would crash the page for a new user.")])
