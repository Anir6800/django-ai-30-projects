import kit
from kit import V
from text import K


def code(o):
    o = K.ops(o)
    o.write("interview/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Max

from interview.models import Answer


def dashboard_stats(user):
    interviews = user.interviews.filter(finished_at__isnull=False).select_related("role")
    totals = interviews.aggregate(average=Avg("score"), best=Max("score"))
    recent = list(interviews[:10])[::-1]  # the last 10 interviews, oldest first
    answers = Answer.objects.filter(interview__in=interviews)
    counter = Counter(point for answer in answers for point in answer.missed)
    top = counter.most_common(6)
    return {
        "count": interviews.count(),
        "average": round(totals["average"] or 0),
        "best": totals["best"] or 0,
        "line_chart": {
            "labels": [f"{i.created_at:%d %b}: {i.role}" for i in recent],
            "values": [i.score for i in recent],
        },
        "bar_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
''')
    o.replace(V, "from .services.session import finish_interview, next_answer, start_interview\n", "from .services.session import finish_interview, next_answer, start_interview\nfrom .services.stats import dashboard_stats\n")
    kit.dashboard(o, [("Interviews", "{{ stats.count }}"), ("Average score", "{{ stats.average }}%"), ("Best score", "{{ stats.best }}%")],
                  ("Score of your last 10 interviews", "Score %"), ("Key points you miss most often", "Times missed"),
                  ("No finished interviews yet.", "interview_start", "Start your first interview"))


LESSON = K.lesson(kit.L17,
    goal="Show the student's progress with three numbers and two charts.",
    outcomes=["Calculate average and best score", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    code=[("interview/services/stats.py", "interviews = user", 6, "Calculate the numbers", ["Only finished interviews are used.", "`aggregate` does the maths in the database.", "`Counter` finds the points missed most often."])] + kit.C17,
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Finish 3 or more interviews to see good charts."],
    expected=["Three cards show total, average and best score", "A line chart shows your scores", "A bar chart shows the points you miss most"],
    task=["Show total interviews, average score and best score.", "Draw a line chart of the last 10 scores.", "Draw a bar chart of the most missed key points.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 interviews", "A new user sees a message, not an error"],
    extra="Add a chart that shows the average score for each role.")
