from kit import Kit
from text import K

def code(o):
    o.write(K.S + "stats.py", '''
"""Numbers for the dashboard. There are no goals and no scores to reach."""
from collections import Counter, defaultdict
from datetime import timedelta

from .patterns import average

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def dashboard_stats(user, today):
    entries = list(user.entries.filter(date__gt=today - timedelta(days=30), date__lte=today))
    by_day, by_weekday = defaultdict(list), defaultdict(list)
    for entry in entries:
        by_day[entry.date].append(entry.mood)
        by_weekday[entry.date.weekday()].append(entry.mood)
    names = Counter(name for entry in entries for name in entry.feeling_names())
    return {
        "count": len(entries),
        "average": average(entry.mood for entry in entries),
        "feeling": names.most_common(1)[0][0] if names else "None",
        "day_chart": {
            "labels": [f"{day:%d %b}" for day in sorted(by_day)],
            "values": [average(by_day[day]) for day in sorted(by_day)],
        },
        "weekday_chart": {
            "labels": WEEKDAYS,
            "values": [average(by_weekday[number]) for number in range(7)],
        },
    }
''')
    o.replace(K.V, "from .services.safety import needs_help\n", "from .services.safety import needs_help\nfrom .services.stats import dashboard_stats\n")
    o.append(K.V, '''

@login_required
@private_page
def dashboard(request):
    stats = dashboard_stats(request.user, timezone.localdate())
    return render(request, "journal/dashboard.html", {"stats": stats})
''')
    K.url(o, "help", '    path("dashboard/", views.dashboard, name="dashboard"),\n')
    K.page(o, "dashboard.html", "Dashboard", '<h1 class="h3">Last 30 days</h1>\n{% if stats.count %}\n'
        + K.tiles([("Entries", "{{ stats.count }}"), ("Average mood (1 to 5)", "{{ stats.average }}"), ("Most common feeling", "{{ stats.feeling }}")])
        + "\n\n" + K.chart_cards([
            ("Mood on the days you wrote", "day-chart", "Line chart of mood by day", "day-data", "stats.day_chart"),
            ("Average mood by weekday", "weekday-chart", "Bar chart of average mood by weekday", "weekday-data", "stats.weekday_chart")])
        + '''
<p class="text-secondary mt-3">There is no target here. Moods go up and down for everyone,
  and days without an entry are completely fine.</p>
{% else %}
<p>No entries in the last 30 days, and that is fine.
  <a href="{% url 'entry_create' %}">Write one</a> when you feel like it.</p>
{% endif %}''', scripts=Kit.CHART_SCRIPTS, load="static")
    K.charts(o, '''
const mood = { y: { min: 0, max: 5, ticks: { stepSize: 1 }, title: { display: true, text: "Mood" } } };
drawChart("day-chart", "day-data", "line", { scales: mood });
drawChart("weekday-chart", "weekday-data", "bar", { scales: mood });
''')
    b = K.T + "base.html"
    o.replace(b, '''          <li class="nav-item"><a class="nav-link" href="{% url 'patterns' %}">''', '''          <li class="nav-item"><a class="nav-link" href="{% url 'dashboard' %}">Dashboard</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'patterns' %}">''')

LESSON = K.L17(
    goal="Show the last 30 days in three calm numbers and two charts, without goals or pressure.",
    outcomes=["Group values by day and weekday", "Send Python data to JavaScript safely", "Design numbers that do not judge"],
    concepts=[("Group by", "Put values with the same day together, then calculate."),
              ("Counter", "A Python tool that counts how often each item appears."),
              ("Kind design", "No points and no targets. A gap in the journal is never shown as a failure.")],
    code=[(K.S + "stats.py", "by_day, by_weekday", 5, "Group the moods", ["One day can have more than one entry.", "`weekday()` gives 0 for Monday and 6 for Sunday."]),
          (K.T + "dashboard.html", "{{ stats.day_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          K.x(Kit.CHART_NOTE)],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Add some invented entries on different days to test the charts."],
    expected=["Three cards show entries, average mood and a common feeling", "A line chart shows the mood on the days you wrote", "A bar chart shows the average for each weekday"],
    mistakes=[("Charts are empty", "Add entries from the last 30 days first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("Days without entries show mood 0", "Leave them out. No entry does not mean a bad mood.")],
    task=["Show the number of entries, average mood and most common feeling.", "Draw a line chart of the mood by day.", "Draw a bar chart of the average mood by weekday.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 entries", "Nothing on the page says the user must write more"],
    extra="Add a button that changes the period from 30 to 90 days.",
    quiz=[("Why do we not show how many days in a row someone wrote?", "It creates pressure and guilt. Resting from writing is fine."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Why is a day without an entry not shown as 0?", "We do not know the mood of that day.")])
