from common import *


def code(o):
    dashboard(o, '''
"""Numbers for the dashboard."""
from collections import Counter

from mailhelper.models import INTENTS, ReceivedEmail


def dashboard_stats(user):
    replies = list(user.replies.select_related("email"))
    answered = {reply.email_id for reply in replies}
    words = [len(reply.text.split()) for reply in replies]
    intents = Counter(reply.intent for reply in replies)
    tones = Counter(reply.email.tone for reply in replies)
    return {
        "count": len(replies),
        "waiting": user.received_emails.exclude(pk__in=answered).count(),
        "average": round(sum(words) / len(words)) if words else 0,
        "intent_chart": chart(INTENTS, intents),
        "tone_chart": chart(ReceivedEmail.TONES, tones),
    }


def chart(choices, counter):
    """Labels and numbers in the same order as the choices."""
    return {
        "labels": [label for _, label in choices],
        "values": [counter[code] for code, _ in choices],
    }
''', [("Replies", "stats.count"), ("Emails without a reply", "stats.waiting"), ("Words in a reply (average)", "stats.average")],
        [("intent", "Kinds of email", "Bar chart of the kinds of email", "bar", '''{
  indexAxis: "y",
  scales: { x: { ticks: { precision: 0 }, title: { display: true, text: "Replies" } } },
}'''), ("tone", "Tone of your replies", "Bar chart of tones", "bar", '''{
  scales: { y: { ticks: { precision: 0 }, title: { display: true, text: "Replies" } } },
}''')], '''<a href="{% url 'write_reply' %}">Write your first reply</a>''')


LESSON = lesson17(
    goal="Show which emails the user gets most often, with three numbers and two charts.",
    outcomes=["Count items with Counter", "Send Python data to JavaScript safely", "Draw charts with Chart.js"],
    concepts=[("Counter", "A Python tool that counts how often each item appears."),
              ("json_script", "A safe way to give Python data to JavaScript."),
              ("Chart.js", "A free JavaScript library that draws charts.")],
    code=[("mailhelper/services/stats.py", "    answered = ", 4, "Calculate the numbers", ["`{ }` makes a set, so each email is counted once.", "`Counter` counts the kinds and the tones."]),
          (T + "dashboard.html", "{{ stats.intent_chart", 2, "Pass data safely", ["`json_script` puts the data in the page as safe JSON.", "Never build JavaScript by joining user text."]),
          ("mailhelper/static/mailhelper/dashboard.js", "function drawChart", 16, "Draw a chart", ["One function draws both charts.", "`options` decides if the bars stand or lie."])],
    build=["Write `services/stats.py`.", "Add the dashboard view and URL.", "Create `dashboard.html` with cards and two canvas tags.", "Write `dashboard.js`.", "Answer all sample emails to see good charts."],
    expected=["Three cards show replies, emails without a reply and average words", "One chart shows the kinds of email", "One chart shows the tones you used"],
    task=["Show total replies, waiting emails and average words.", "Draw a bar chart of the kinds of email.", "Draw a bar chart of the tones.", "Show a friendly message when there is no data."],
    done=["Both charts are visible after 3 replies", "A new user sees a message, not an error"],
    extra="Add a chart that shows the number of replies for each day.",
    quiz=[("What does Counter do?", "It counts how often each item appears."),
          ("Why use json_script?", "It passes data to JavaScript safely."),
          ("What does Counter give for an item that never appeared?", "It gives 0, not an error.")])
code, LESSON = part(code, LESSON)
