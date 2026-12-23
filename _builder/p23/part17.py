import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.dashboard(o, '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg

from services_app.models import Booking, Category, Provider


def dashboard_stats(user):
    counts = Counter(user.bookings.values_list("status", flat=True))
    prices = dict(
        Provider.objects.order_by().values_list("category").annotate(average=Avg("rate"))
    )
    return {
        "count": sum(counts.values()),
        "completed": counts["completed"],
        "incoming": Booking.objects.filter(provider__owner=user, status="requested").count(),
        "status_chart": {
            "labels": ["Waiting", "Accepted", "Declined", "Completed", "Cancelled"],
            "values": [counts[value] for value in Booking.Status.values],
        },
        "price_chart": {
            "labels": Category.labels,
            "values": [round(prices.get(value, 0)) for value in Category.values],
        },
    }
''', [("My bookings", "{{ stats.count }}"), ("Completed", "{{ stats.completed }}"), ("Requests waiting for my answer", "{{ stats.incoming }}")],
    [("status", "status_chart", "My bookings by status", "Bar chart of bookings by status"),
     ("price", "price_chart", "Average price per hour, by service", "Bar chart of average prices")], '''
drawChart("status-chart", "status-data", "bar", {
  scales: { y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Bookings" } } },
});
drawChart("price-chart", "price-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, title: { display: true, text: "Rupees per hour" } } },
});
''', '''<p>No bookings yet. <a href="{% url 'nearby' %}">Find a provider near you</a>.</p>''', has="stats.count or stats.incoming")
    o.replace("services_app/views.py", "import area_map, find_nearby\n", "import area_map, find_nearby\nfrom .services.stats import dashboard_stats\n")
    o.menu("Bookings", "dashboard", "Dashboard")

LESSON = k.t(dict(
    title="Dashboard and charts",
    goal="Show your bookings and the usual price of every service with numbers and charts.",
    outcomes=["Group rows and calculate an average", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("Aggregation", "Asking the database for an average, maximum or total."),
              ("Counter", "A Python tool that counts how often each item appears."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("services_app/services/stats.py", "counts = Counter", 4, "Calculate the numbers", ["`Counter` counts the bookings of each status.", "`values_list` and `annotate` give one average price for each category."]),
          ("services_app/templates/services_app/dashboard.html", "{{ stats.status_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("services_app/static/services_app/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`options` changes the direction and the titles."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Make 3 or more bookings to see good charts."],
    expected=["Three cards show bookings, completed work and waiting requests", "One chart shows your bookings by status", "One chart compares the average price of each service"],
    mistakes=[("Charts are empty", "Make a booking first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show the number of bookings and completed bookings.", "Draw a bar chart of bookings by status.", "Draw a bar chart of average prices.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after one booking", "A new user sees a message, not an error"],
    extra="Add a chart that counts providers by area.",
    quiz=[("What does Avg do?", "It calculates the average in the database."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Rates are 200, 250, 300 and 350. What is the average?", "275.")]))
