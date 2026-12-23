import kit
from kit import V
from text import K


def code(o):
    o = K.ops(o)
    o.write("docs/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from .summary import percent_shorter


def dashboard_stats(user):
    summaries = list(user.summaries.select_related("document__category"))
    before = sum(item.words_before for item in summaries)
    after = sum(item.words_after for item in summaries)
    recent = summaries[:10][::-1]  # the last 10 summaries, oldest first
    top = Counter(item.document.category.name for item in summaries).most_common(6)
    return {
        "count": len(summaries),
        "words_before": before,
        "shorter": percent_shorter(before, after),
        "line_chart": {
            "labels": [f"{s.created_at:%d %b}: {s.document.title}" for s in recent],
            "values": [s.shorter for s in recent],
        },
        "bar_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
''')
    o.replace(V, "from .services.summary import LENGTHS\n", "from .services.stats import dashboard_stats\nfrom .services.summary import LENGTHS\n")
    kit.dashboard(o, [("Summaries", "{{ stats.count }}"), ("Words in the documents", "{{ stats.words_before }}"), ("Shorter in total", "{{ stats.shorter }}%")],
                  ("How much shorter your last 10 summaries are", "Shorter %"), ("Summaries for each category", "Summaries"),
                  ("No summaries yet.", "document_list", "Choose a document and make a summary"))


LESSON = K.lesson(kit.L17,
    goal="Show the user's reading history with three numbers and two charts.",
    outcomes=["Calculate totals with Python", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    concepts=[("Total", "We add the words of all summaries and compare before with after."),
              ("Counter", "A Python tool that counts how often each item appears."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("docs/services/stats.py", "summaries = list", 5, "Calculate the numbers", ["Only the user's own summaries are used.", "`[:10][::-1]` takes the newest 10 and turns them around.", "`Counter` counts the summaries for each category."])] + kit.C17,
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Make 3 or more summaries to see good charts."],
    expected=["Three cards show summaries, words and how much shorter", "A line chart shows your last 10 summaries", "A bar chart shows your summaries for each category"],
    task=["Show the number of summaries, total words and percent shorter.", "Draw a line chart of the last 10 summaries.", "Draw a bar chart of summaries for each category.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 summaries", "A new user sees a message, not an error"],
    extra="Add a chart that shows your most common keywords.",
    quiz=[("What does [::-1] do to a list?", "It turns the list around."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("Which chart is better for changes over time?", "A line chart.")])
