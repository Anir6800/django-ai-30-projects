T = "analyzer/templates/analyzer/"

def code(o):
    V = "analyzer/views.py"
    o.write("analyzer/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Max


def dashboard_stats(user):
    analyses = user.analyses.select_related("job")
    totals = analyses.aggregate(average=Avg("score"), best=Max("score"))
    recent = list(analyses[:10])[::-1]  # the last 10 results, oldest first
    counter = Counter(skill for analysis in analyses for skill in analysis.missing)
    top = counter.most_common(6)
    return {
        "count": analyses.count(),
        "average": round(totals["average"] or 0),
        "best": totals["best"] or 0,
        "score_chart": {
            "labels": [f"{a.created_at:%d %b}: {a.job.title}" for a in recent],
            "values": [a.score for a in recent],
        },
        "skill_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
''')
    o.replace(V, "import run_analysis\n", "import run_analysis\nfrom .services.stats import dashboard_stats\n")
    o.append(V, '''

@login_required
def dashboard(request):
    return render(request, "analyzer/dashboard.html", {"stats": dashboard_stats(request.user)})
''')
    o.replace("analyzer/urls.py", '''    path("analyze/",''', '''    path("dashboard/", views.dashboard, name="dashboard"),
    path("analyze/",''')
    o.write(T + "dashboard.html", '''
{% extends "analyzer/base.html" %}
{% load static %}

{% block title %}Dashboard | Skill-Gap Analyzer{% endblock %}

{% block content %}
<h1 class="h3">Dashboard</h1>
<div class="row g-3 mb-3">
  <div class="col-md-4"><div class="card card-body">
    <span class="text-secondary">Analyses</span><strong class="fs-2">{{ stats.count }}</strong></div></div>
  <div class="col-md-4"><div class="card card-body">
    <span class="text-secondary">Average score</span><strong class="fs-2">{{ stats.average }}%</strong></div></div>
  <div class="col-md-4"><div class="card card-body">
    <span class="text-secondary">Best score</span><strong class="fs-2">{{ stats.best }}%</strong></div></div>
</div>

{% if stats.count %}
<div class="row g-3">
  <div class="col-lg-6"><div class="card card-body">
    <h2 class="h6">Score of your last 10 results</h2>
    <div class="chart-box"><canvas id="score-chart" role="img" aria-label="Line chart of scores"></canvas></div>
  </div></div>
  <div class="col-lg-6"><div class="card card-body">
    <h2 class="h6">Skills you miss most often</h2>
    <div class="chart-box"><canvas id="skill-chart" role="img" aria-label="Bar chart of missing skills"></canvas></div>
  </div></div>
</div>
{{ stats.score_chart|json_script:"score-data" }}
{{ stats.skill_chart|json_script:"skill-data" }}
{% else %}
<p>No results yet. <a href="{% url 'analyze' %}">Start your first analysis</a>.</p>
{% endif %}
{% endblock %}

{% block scripts %}
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.js"></script>
<script src="{% static 'analyzer/dashboard.js' %}"></script>
{% endblock %}
''')
    o.write("analyzer/static/analyzer/dashboard.js", '''
const BRAND = "#0f766e";

function readData(id) {
  const element = document.getElementById(id);
  return element ? JSON.parse(element.textContent) : null;
}

function drawChart(canvasId, dataId, type, options) {
  const data = readData(dataId);
  if (!data) return;
  new Chart(document.getElementById(canvasId), {
    type: type,
    data: {
      labels: data.labels,
      datasets: [{ data: data.values, borderColor: BRAND, backgroundColor: BRAND }],
    },
    options: {
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      ...options,
    },
  });
}

drawChart("score-chart", "score-data", "line", {
  scales: { y: { min: 0, max: 100, title: { display: true, text: "Score %" } }, x: { ticks: { display: false } } },
});
drawChart("skill-chart", "skill-data", "bar", {
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Times missing" } } },
});
''')
    o.append("analyzer/static/analyzer/style.css", "\n.chart-box { position: relative; height: 260px; }\n")
    o.replace(T + "base.html", '''          {% if user.is_authenticated %}
          <li''', '''          {% if user.is_authenticated %}
          <li class="nav-item"><a class="nav-link" href="{% url 'dashboard' %}">Dashboard</a></li>
          <li''')

LESSON = dict(
    title="Dashboard and charts",
    goal="Show the student's progress with three numbers and two charts.",
    outcomes=["Calculate average and best score", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("Aggregation", "Asking the database for an average, maximum or total."),
              ("Counter", "A Python tool that counts how often each item appears."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("analyzer/services/stats.py", "analyses = user", 5, "Calculate the numbers", ["`aggregate` does the maths in the database.", "`Counter` finds the skills missing most often."]),
          ("analyzer/templates/analyzer/dashboard.html", "{{ stats.score_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("analyzer/static/analyzer/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`type` is line or bar."])],
    run=["pip install -r requirements.txt", "python manage.py migrate", "python manage.py seed_demo", "python manage.py runserver"],
    open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Run 3 or more analyses to see good charts."],
    expected=["Three cards show total, average and best score", "A line chart shows your scores", "A bar chart shows the skills you miss most"],
    mistakes=[("Charts are empty", "Do some analyses first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show total analyses, average score and best score.", "Draw a line chart of the last 10 scores.", "Draw a bar chart of the most common missing skills.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 analyses", "A new user sees a message, not an error"],
    extra="Add a chart that compares missing skills by category.",
    quiz=[("What does Avg do?", "It calculates the average in the database."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Which chart is better for progress over time?", "A line chart.")])
