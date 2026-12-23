from kit import Kit
from text import K

def code(o):
    o.write(K.S + "stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from teams.models import Invite, Profile


def dashboard_stats(user):
    ideas = user.ideas.prefetch_related("skills")
    invites = Invite.objects.filter(idea__owner=user)
    by_status = Counter(invites.values_list("status", flat=True))

    # Skills that my ideas still miss, and how many open students have each one.
    missing = Counter(name for idea in ideas for name in idea.missing_skills())
    skills = [name for name, _ in missing.most_common(6)]
    people = Counter(
        Profile.objects.filter(is_open=True).exclude(user=user)
        .values_list("skills__name", flat=True)
    )
    return {
        "ideas": len(ideas),
        "invites": sum(by_status.values()),
        "teammates": by_status["accepted"],
        "status_chart": {
            "labels": [label for _, label in Invite.STATUSES],
            "values": [by_status[key] for key, _ in Invite.STATUSES],
        },
        "skill_chart": {"labels": skills, "values": [people[name] for name in skills]},
    }
''')
    o.replace(K.V, "rank_people, score_person, suggest_team\n", "rank_people, score_person, suggest_team\nfrom .services.stats import dashboard_stats\n")
    o.append(K.V, '''

@login_required
def dashboard(request):
    return render(request, "teams/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    K.url(o, "about", '    path("dashboard/", views.dashboard, name="dashboard"),\n')
    K.page(o, "dashboard.html", "Dashboard", '<h1 class="h3">Dashboard</h1>\n'
        + K.tiles([("My ideas", "{{ stats.ideas }}"), ("Invites sent", "{{ stats.invites }}"), ("Teammates", "{{ stats.teammates }}")])
        + "\n\n{% if stats.ideas %}\n" + K.chart_cards([
            ("Answers to your invites", "status-chart", "Bar chart of invite answers", "status-data", "stats.status_chart"),
            ("Students who have the skills you still need", "skill-chart", "Bar chart of available students per skill", "skill-data", "stats.skill_chart")])
        + '''
{% else %}
<p>No ideas yet. <a href="{% url 'idea_create' %}">Add your first idea</a>.</p>
{% endif %}''', scripts=Kit.CHART_SCRIPTS, load="static")
    K.charts(o, '''
drawChart("status-chart", "status-data", "bar", {
  scales: { y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Invites" } } },
});
drawChart("skill-chart", "skill-data", "bar", {
  indexAxis: "y",
  scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Students" } } },
});
''')
    base = K.T + "base.html"
    o.replace(base, '''          <li class="nav-item"><a class="nav-link" href="{% url 'profile' %}">''', '''          <li class="nav-item"><a class="nav-link" href="{% url 'dashboard' %}">Dashboard</a></li>
          <li class="nav-item"><a class="nav-link" href="{% url 'profile' %}">''')

LESSON = K.L17(
    goal="Show the progress of your team search with three numbers and two charts.",
    outcomes=["Count rows by status", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    code=[(K.S + "stats.py", "missing = Counter", 6, "Skills still missing", ["`Counter` finds the skills your ideas miss most often.", "Then we count the open students who have each skill."]),
          (K.T + "dashboard.html", "{{ stats.status_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          K.x(Kit.CHART_NOTE)],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Add an idea and send 2 or more invites to see good charts."],
    expected=["Three cards show ideas, invites and teammates", "One chart shows the answers to your invites", "One chart shows how many students have each missing skill"],
    task=["Show the number of ideas, invites and teammates.", "Draw a bar chart of invite answers.", "Draw a bar chart of students who have the missing skills.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after you add an idea", "A new user sees a message, not an error"],
    extra="Add a chart that shows which free day is most common among students.",
    quiz=[("What does Counter do?", "It counts how often each item appears."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("A skill has 0 students in the chart. What can you do?", "Learn it yourself, or change the idea so it is not needed.")])
