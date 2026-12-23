import kit
from kit import V
from text import K


def code(o):
    o = K.ops(o)
    o.write("speaking/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Max


def dashboard_stats(user):
    attempts = user.attempts.select_related("phrase")
    totals = attempts.aggregate(average=Avg("score"), best=Max("score"))
    recent = list(attempts[:10])[::-1]  # the last 10 attempts, oldest first
    counter = Counter(word for attempt in attempts for word in attempt.missed)
    top = counter.most_common(6)
    return {
        "count": attempts.count(),
        "average": round(totals["average"] or 0),
        "best": totals["best"] or 0,
        "line_chart": {
            "labels": [f"{a.created_at:%d %b}: {a.phrase}" for a in recent],
            "values": [a.score for a in recent],
        },
        "bar_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
''')
    o.replace(V, "import save_attempt\n", "import save_attempt\nfrom .services.stats import dashboard_stats\n")
    kit.dashboard(o, [("Attempts", "{{ stats.count }}"), ("Average score", "{{ stats.average }}%"), ("Best score", "{{ stats.best }}%")],
                  ("Score of your last 10 attempts", "Score %"), ("Words you miss most often", "Times missed or close"),
                  ("No attempts yet.", "phrase_list", "Choose your first phrase"))


LESSON = K.lesson(kit.L17,
    goal="Show the student's progress with three numbers and two charts.",
    outcomes=["Calculate average and best score", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    code=[("speaking/services/stats.py", "attempts = user", 5, "Calculate the numbers", ["`aggregate` does the maths in the database.", "`Counter` finds the words missed most often."])] + kit.C17,
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Save 3 or more attempts to see good charts."],
    expected=["Three cards show total, average and best score", "A line chart shows your scores", "A bar chart shows the words you miss most"],
    task=["Show total attempts, average score and best score.", "Draw a line chart of the last 10 scores.", "Draw a bar chart of the most missed words.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 attempts", "A new user sees a message, not an error"],
    extra="Add a chart that shows the average score for each language.")
