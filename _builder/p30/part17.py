import kit
from kit import V
from text import K


def code(o):
    o = K.ops(o)
    o.write("news/services/stats.py", '''
"""Numbers for the dashboard."""
from django.db.models import Avg

from .signs import KINDS


def dashboard_stats(user):
    reports = user.reports.select_related("article")
    recent = list(reports[:10])[::-1]  # the last 10 reports, oldest first
    totals = {kind: sum(r.counts.get(kind, 0) for r in reports) for kind in KINDS}
    return {
        "count": len(reports),
        "average": round(reports.aggregate(value=Avg("rate"))["value"] or 0, 1),
        "calm": sum(r.level == "Few signs" for r in reports),
        "line_chart": {
            "labels": [f"{r.created_at:%d %b}: {r.article.title}" for r in recent],
            "values": [r.rate for r in recent],
        },
        "bar_chart": {
            "labels": [KINDS[kind][0] for kind in totals],
            "values": list(totals.values()),
        },
    }
''')
    o.replace(V, "from .services.reports import create_report\n", "from .services.reports import create_report\nfrom .services.stats import dashboard_stats\n")
    kit.dashboard(o, [("Reports", "{{ stats.count }}"), ("Average signs in 100 words", "{{ stats.average }}"), ("Stories with few signs", "{{ stats.calm }}")],
                  ("Signs in 100 words: your last 10 reports", "Signs in 100 words"), ("Kinds of signs you have found", "Signs"),
                  ("No reports yet.", "article_list", "Choose an article and check it"), line_max="")


LESSON = K.lesson(kit.L17,
    goal="Show what the user has read with three numbers and two charts.",
    outcomes=["Calculate an average in the database", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    concepts=[("Aggregation", "Asking the database for an average, maximum or total."),
              ("Dictionary", "Python pairs of name and value. We keep one total for each kind."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("news/services/stats.py", "reports = user", 3, "Calculate the numbers", ["Only the user's own reports are used.", "`[:10][::-1]` takes the newest 10 and turns them around.", "We add the signs of each kind over all reports."])] + kit.C17,
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Check 3 or more stories to see good charts."],
    expected=["Three cards show reports, average signs and calm stories", "A line chart shows your last 10 reports", "A bar chart shows the four kinds of signs"],
    task=["Show the number of reports and the average signs.", "Draw a line chart of the last 10 reports.", "Draw a bar chart of the four kinds of signs.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 reports", "A new user sees a message, not an error"],
    extra="Show the average for each category. Do not call a newspaper good or bad from a few stories.")
