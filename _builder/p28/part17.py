import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.dashboard(o, '''
"""Numbers for the dashboard."""
from django.db.models import Avg

from parking.models import HourRecord


def average_by(field):
    """The average percent for each hour or each area."""
    groups = HourRecord.objects.order_by(field).values_list(field)
    rows = groups.annotate(average=Avg("percent"))
    return [(name, round(average)) for name, average in rows]


def dashboard_stats(user):
    bookings = list(user.bookings.filter(cancelled=False))
    by_hour = average_by("hour")
    by_area = sorted(average_by("area__name"), key=lambda row: -row[1])
    return {
        "count": len(bookings),
        "hours": sum(booking.hours for booking in bookings),
        "spent": sum(booking.price for booking in bookings),
        "hour_chart": {
            "labels": [f"{hour}:00" for hour, _ in by_hour],
            "values": [average for _, average in by_hour],
        },
        "area_chart": {
            "labels": [name for name, _ in by_area],
            "values": [average for _, average in by_area],
        },
    }
''', [("My bookings", "{{ stats.count }}"), ("Hours booked", "{{ stats.hours }}"), ("Total price", "Rs {{ stats.spent }}")],
    [("hour", "hour_chart", "How full are all areas during the day?", "Line chart of the average percent for each hour"),
     ("area", "area_chart", "Which area is usually the fullest?", "Bar chart of the average percent for each area")], '''
drawChart("hour-chart", "hour-data", "line", {
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Percent full" } } },
});
drawChart("area-chart", "area-data", "bar", {
  indexAxis: "y",
  scales: { x: { min: 0, max: 100, title: { display: true, text: "Percent full" } } },
});
''', '''<p>No past data yet. Run <code>python manage.py seed_demo</code> to add sample data.</p>''', has="stats.hour_chart.values")
    o.replace("@T@dashboard.html", "\n{% else %}\n<p>No past", '''
<p class="small text-secondary mt-3">Both charts use 28 days of made-up past data.</p>
{% else %}
<p>No past''')
    o.replace("parking/views.py", "import busy_hours\n", "import busy_hours\nfrom .services.stats import dashboard_stats\n")
    o.menu("My bookings", "dashboard", "Dashboard")

LESSON = k.t(dict(
    title="Dashboard and charts",
    goal="Show your bookings and the busiest hours and places with numbers and charts.",
    outcomes=["Group rows and calculate an average", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("Aggregation", "Asking the database for an average, maximum or total."),
              ("Group by", "One result for each group, for example one average for each hour."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("parking/services/stats.py", "def average_by", 5, "One average for each group", ["`values_list` and `annotate` together make the groups.", "The same function works for hours and for areas."]),
          ("parking/templates/parking/dashboard.html", "{{ stats.hour_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("parking/static/parking/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`type` decides between a line and bars."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Book 2 or more slots to see your own numbers."],
    expected=["Three cards show bookings, hours and total price", "The line chart shows which hours are busy", "The bar chart shows the fullest area first"],
    mistakes=[("Charts are empty", "Run `python manage.py seed_demo` to add past data."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show the number of bookings, hours and the total price.", "Draw a line chart of the average use by hour.", "Draw a bar chart of the average use by area.", "Show a friendly message when there is no data."],
    done=["Both charts are visible", "A cancelled booking is not in the total price"],
    extra="Add a chart that compares weekdays and weekends.",
    quiz=[("What does Avg do?", "It calculates the average in the database."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Three hours are 40, 60 and 80 percent full. What is the average?", "60 percent.")]))
