from kit import Kit
from text import K

def code(o):
    o.write(K.S + "stats.py", '''
"""Numbers for the dashboard. No streaks, no calories and no targets."""
from collections import Counter
from datetime import timedelta

from fitness.models import Exercise, WorkoutLog


def dashboard_stats(user, today):
    first = today - timedelta(days=27)
    logs = list(WorkoutLog.objects.filter(
        plan__user=user, date__range=(first, today)).select_related("plan"))
    weeks, areas = [0, 0, 0, 0], Counter()
    for log in logs:
        weeks[(log.date - first).days // 7] += log.minutes
        for step in log.plan.week[log.day]["steps"]:
            areas[step.get("muscle")] += step["minutes"]  # warm-up has no area
    efforts = Counter(log.get_effort_display() for log in logs)
    starts = [first + timedelta(days=7 * number) for number in range(4)]
    return {
        "count": len(logs),
        "minutes": sum(weeks),
        "effort": efforts.most_common(1)[0][0] if efforts else "None",
        "week_chart": {"labels": [f"From {day:%d %b}" for day in starts], "values": weeks},
        "area_chart": {
            "labels": [label for key, label in Exercise.MUSCLES],
            "values": [areas[key] for key, label in Exercise.MUSCLES],
        },
    }
''')
    text = (o.root / K.V).read_text()
    line = next(l for l in text.splitlines() if l.startswith("from django.views.decorators.http"))
    o.replace(K.V, line + "\n", "from django.utils import timezone\n" + line + "\n")
    o.replace(K.V, "from .services.plans import mark_done, save_plan\n", "from .services.plans import mark_done, save_plan\nfrom .services.stats import dashboard_stats\n")
    o.append(K.V, '''

@login_required
def dashboard(request):
    stats = dashboard_stats(request.user, timezone.localdate())
    return render(request, "fitness/dashboard.html", {"stats": stats})
''')
    K.url(o, "log_delete", '    path("dashboard/", views.dashboard, name="dashboard"),\n')
    K.page(o, "dashboard.html", "Dashboard", '<h1 class="h3">Last 4 weeks</h1>\n{% if stats.count %}\n'
        + K.tiles([("Workouts", "{{ stats.count }}"), ("Minutes", "{{ stats.minutes }}"), ("Mostly felt", "{{ stats.effort }}")])
        + "\n\n" + K.chart_cards([
            ("Minutes in each week", "week-chart", "Bar chart of minutes in each week", "week-data", "stats.week_chart"),
            ("Minutes for each area", "area-chart", "Bar chart of minutes for each area", "area-data", "stats.area_chart")])
        + '''
<p class="text-secondary mt-3">There is no target here. Weeks with exams, travel or illness look
  different, and that is fine. If it mostly feels too hard, choose fewer minutes.</p>
{% else %}
<p>No workouts in the last 4 weeks. <a href="{% url 'planner' %}">Make a week</a>
  and mark a workout when you do one.</p>
{% endif %}''', scripts=Kit.CHART_SCRIPTS, load="static")
    K.charts(o, '''
const scale = { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Minutes" } };
drawChart("week-chart", "week-data", "bar", { scales: { y: scale } });
drawChart("area-chart", "area-data", "bar", { indexAxis: "y", scales: { x: scale } });
''')
    K.nav(o, "My plans", "dashboard", "Dashboard")

LESSON = K.L17(
    goal="Show the last four weeks in three numbers and two charts, without targets or pressure.",
    outcomes=["Put dates into week groups", "Send Python data to JavaScript safely", "Design numbers that do not judge"],
    concepts=[("Integer division", "`//` drops the rest. Day 0 to 6 becomes week 0, day 7 to 13 becomes week 1."),
              ("Counter", "A Python tool that adds up values for each name."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[(K.S + "stats.py", "for log in logs:", 4, "Add up the minutes", ["`days // 7` gives the week number from 0 to 3.", "Each step adds its minutes to one area."]),
          (K.T + "dashboard.html", "{{ stats.week_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          K.x(Kit.CHART_NOTE)],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Mark some workouts as done to test the charts."],
    expected=["Three cards show workouts, minutes and the usual effort", "A bar chart shows the minutes of the last four weeks", "A second chart shows the minutes for each area"],
    task=["Show the number of workouts, the minutes and the usual effort.", "Draw a chart of minutes for each week.", "Draw a chart of minutes for each area.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after one workout", "Nothing on the page says the user must do more"],
    extra="Add a small table with the effort of the last five workouts.",
    quiz=[("Why do we not count days in a row?", "It pushes people to train when they are ill or tired."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("What is 13 // 7 in Python?", "1")])
