from kit import Kit
from text import K

def code(o):
    o.write(K.S + "stats.py", '''
"""Numbers for the dashboard."""
from django.db.models import Count, Q

from .requests import requests_of


def count_people(skills, link, user):
    """How many other open students teach (or want) each skill."""
    others = Q(**{f"{link}__is_open": True}) & ~Q(**{f"{link}__user": user})
    rows = skills.annotate(people=Count(link, filter=others, distinct=True))
    return {"labels": [s.name for s in rows], "values": [s.people for s in rows]}


def dashboard_stats(user, profile):
    requests = requests_of(user)
    return {
        "requests": requests.count(),
        "active": requests.filter(status="accepted").count(),
        "messages": profile.message_set.count(),
        "learner_chart": count_people(profile.teaches.all(), "learners", user),
        "teacher_chart": count_people(profile.learns.all(), "teachers", user),
    }
''')
    o.replace(K.V, "requests_of, send_request\n", "requests_of, send_request\nfrom .services.stats import dashboard_stats\n")
    o.append(K.V, '''

@login_required
def dashboard(request):
    me = Profile.objects.filter(user=request.user).first()
    stats = dashboard_stats(request.user, me) if me else None
    return render(request, "exchange/dashboard.html", {"stats": stats})
''')
    K.url(o, "about", '    path("dashboard/", views.dashboard, name="dashboard"),\n')
    K.page(o, "dashboard.html", "Dashboard", '<h1 class="h3">Dashboard</h1>\n{% if stats %}\n'
        + K.tiles([("Requests", "{{ stats.requests }}"), ("Active exchanges", "{{ stats.active }}"), ("Messages you wrote", "{{ stats.messages }}")])
        + "\n\n" + K.chart_cards([
            ("Students who want what you teach", "learner-chart", "Bar chart of learners per skill", "learner-data", "stats.learner_chart"),
            ("Students who teach what you want", "teacher-chart", "Bar chart of teachers per skill", "teacher-data", "stats.teacher_chart")])
        + '''
{% else %}
<p>Nothing to show yet. <a href="{% url 'profile_edit' %}">Make your profile first</a>.</p>
{% endif %}''', scripts=Kit.CHART_SCRIPTS, load="static")
    K.charts(o, '''
const people = {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Students" } } },
};
drawChart("learner-chart", "learner-data", "bar", people);
drawChart("teacher-chart", "teacher-data", "bar", people);
''')
    o.replace(K.T + "base.html", '''          <li class="nav-item"><a class="nav-link" href="{% url 'profile' %}">''', '''          <li class="nav-item"><a class="nav-link" href="{% url 'dashboard' %}">Dashboard</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'profile' %}">''')

LESSON = K.L17(
    goal="Show your exchanges in three numbers, and two charts with demand and supply for your skills.",
    outcomes=["Count connected rows with annotate", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    concepts=[("annotate", "Adds a calculated value, such as a count, to every row."),
              ("Demand and supply", "Demand: who wants a skill. Supply: who can teach it."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[(K.S + "stats.py", "def count_people", 5, "One function for both charts", ["`link` is `teachers` or `learners`.", "Hidden profiles and you yourself are not counted."]),
          (K.T + "dashboard.html", "{{ stats.learner_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          K.x(Kit.CHART_NOTE)],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Send a request and open the dashboard."],
    expected=["Three cards show requests, active exchanges and messages", "One chart shows who wants the skills you teach", "One chart shows who teaches the skills you want"],
    task=["Show the number of requests, active exchanges and messages.", "Draw a chart of students who want your skills.", "Draw a chart of students who teach what you want.", "Show a friendly message when there is no profile."],
    done=["Both charts are visible after you make a profile", "A new user sees a message, not an error"],
    extra="Add a chart of the 5 most wanted skills in the whole college.",
    quiz=[("What does annotate do?", "It adds a calculated value to every row."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Many want a skill, but nobody teaches it. What does this tell you?", "A student who learns to teach it will easily find partners.")])
