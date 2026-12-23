import kit
from kit import V
from text import K


def code(o):
    o = K.ops(o)
    o.write("lectures/services/stats.py", '''
"""Numbers for the dashboard."""
from collections import Counter

from django.db.models import Avg, Max

from lectures.models import QuizResult


def dashboard_stats(user):
    notes = user.notes.select_related("lecture__subject")
    results = QuizResult.objects.filter(notes__owner=user).select_related("notes__lecture")
    totals = results.aggregate(average=Avg("score"), best=Max("score"))
    recent = list(results[:10])[::-1]  # the last 10 quizzes, oldest first
    top = Counter(item.lecture.subject.name for item in notes).most_common(6)
    return {
        "count": len(notes),
        "average": round(totals["average"] or 0),
        "best": totals["best"] or 0,
        "line_chart": {
            "labels": [f"{r.created_at:%d %b}: {r.notes.lecture.title}" for r in recent],
            "values": [r.score for r in recent],
        },
        "bar_chart": {
            "labels": [name for name, _ in top],
            "values": [total for _, total in top],
        },
    }
''')
    o.replace(V, "import check_quiz, create_notes\n", "import check_quiz, create_notes\nfrom .services.stats import dashboard_stats\n")
    o.replace(V, "from .services.study import check_quiz, create_notes\nfrom .services.stats import dashboard_stats\n", "from .services.stats import dashboard_stats\nfrom .services.study import check_quiz, create_notes\n")
    kit.dashboard(o, [("Sets of notes", "{{ stats.count }}"), ("Average quiz score", "{{ stats.average }}%"), ("Best quiz score", "{{ stats.best }}%")],
                  ("Score of your last 10 quizzes", "Score %"), ("Notes for each subject", "Sets of notes"),
                  ("No notes yet.", "lecture_list", "Choose a lecture and make notes"))


LESSON = K.lesson(kit.L17,
    goal="Show the student's progress with three numbers and two charts.",
    outcomes=["Calculate average and best score", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    code=[("lectures/services/stats.py", "results = Quiz", 4, "Calculate the numbers", ["Only the user's own quizzes are used.", "`aggregate` does the maths in the database.", "`Counter` counts the notes for each subject."])] + kit.C17,
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Take 3 or more quizzes to see good charts."],
    expected=["Three cards show notes, average and best quiz score", "A line chart shows your quiz scores", "A bar chart shows your notes for each subject"],
    task=["Show the number of notes, average score and best score.", "Draw a line chart of the last 10 quiz scores.", "Draw a bar chart of notes for each subject.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 quizzes", "A new user sees a message, not an error"],
    extra="Add a chart that shows the average quiz score for each subject.")
