import kit
from text import k

def code(o):
    o = k.ops(o)
    kit.dashboard(o, '''
"""Numbers for the dashboard."""
from collections import Counter

from django.utils import timezone

from donors.models import BloodGroup, ContactRequest, Donor

from .matching import can_donate_by


def dashboard_stats(user):
    today = timezone.localdate()
    listed = Donor.objects.visible_to(user).filter(available=True)
    ready = Counter(donor.blood_group for donor in listed if can_donate_by(donor, today))
    requests = ContactRequest.objects.filter(need__owner=user)
    answers = Counter(requests.values_list("status", flat=True))
    return {
        "ready": sum(ready.values()),
        "needs": user.needs.count(),
        "accepted": answers["accepted"],
        "group_chart": {
            "labels": BloodGroup.values,
            "values": [ready[group] for group in BloodGroup.values],
        },
        "answer_chart": {
            "labels": ["Waiting", "Accepted", "Declined"],
            "values": [answers["pending"], answers["accepted"], answers["declined"]],
        },
    }
''', [("Donors who can give today", "{{ stats.ready }}"), ("My blood needs", "{{ stats.needs }}"), ("Requests accepted", "{{ stats.accepted }}")],
    [("group", "group_chart", "Donors who can give today, by blood group", "Bar chart of donors by blood group"),
     ("answer", "answer_chart", "Answers to my requests", "Bar chart of answers")], '''
const wholeNumbers = { beginAtZero: true, ticks: { precision: 0 } };
drawChart("group-chart", "group-data", "bar", {
  scales: { y: { ...wholeNumbers, title: { display: true, text: "Donors" } } },
});
drawChart("answer-chart", "answer-data", "bar", {
  indexAxis: "y",
  scales: { x: { ...wholeNumbers, title: { display: true, text: "Requests" } } },
});
''', "<p>No donors are listed yet.</p>", has="stats.ready or stats.needs")
    o.replace("donors/views.py", "import match_map\n", "import match_map\nfrom .services.stats import dashboard_stats\n")
    o.menu("Requests", "dashboard", "Dashboard")

LESSON = k.t(dict(
    title="Dashboard and charts",
    goal="Show how many donors can give today and how your requests are going.",
    outcomes=["Count items with Counter", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    analogy="A dashboard is like the score screen in a cricket match. You do not read every ball. One look tells you how the game is going.",
    concepts=[("Counter", "A Python tool that counts how often each item appears."),
              ("json_script", "A safe way to give Python data to JavaScript."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("donors/services/stats.py", "listed = Donor", 4, "Count the donors", ["We count only donors who may give today.", "The same `can_donate_by` rule is used for matching."]),
          ("donors/templates/donors/dashboard.html", "{{ stats.group_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("donors/static/donors/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`options` changes the direction and the titles."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/dashboard/",
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Send a few requests to see the second chart."],
    expected=["Three cards show donors, needs and accepted requests", "One chart shows donors for each blood group", "One chart shows the answers to your requests"],
    mistakes=[("The second chart is empty", "Ask a donor first."),
              ("`Chart is not defined`", "Load the Chart.js link before `dashboard.js`."),
              ("The chart keeps growing", "Put the canvas in a box with a fixed height.")],
    task=["Show the number of donors who can give today.", "Draw a bar chart of donors by blood group.", "Draw a bar chart of answers to your requests.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after one request", "A new user sees the page without an error"],
    extra="Add a chart that counts donors by area.",
    quiz=[("What does Counter do?", "It counts how often each item appears."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Does the chart show who the donors are?", "No. It shows only totals, so nobody can be recognised.")]))
