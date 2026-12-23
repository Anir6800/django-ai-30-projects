from common import *


def code(o):
    ai_settings(o)
    o.write("expenses/services/tips.py", '''
"""Simple saving tips from our own rules. Used in demo mode."""


def rule_tips(data):
    tips = []
    for row in data["categories"]:
        if row["over"]:
            extra = row["total"] - row["budget"]
            tips.append(f"{row['name']} is Rs. {extra:.0f} over your budget. "
                        "Set a weekly limit for it next month.")
    # We never ask anyone to save money on health.
    rows = [row for row in data["categories"] if row["name"] != "Health"]
    rising = max(rows, key=lambda row: row["difference"], default=None)
    if data["previous"] and rising and rising["difference"] > 0:
        tips.append(f"{rising['name']} grew the most: Rs. {rising['difference']:.0f} more than "
                    "last month. Look at these expenses first.")
    if data["unusual"]:
        tips.append("For a big purchase, wait one day and compare prices before you pay.")
    if not any(row["budget"] for row in data["categories"]):
        tips.append("Set a budget for your two biggest categories.")
    if not tips:
        tips.append("Well done. You stayed inside your budgets. Move the saved money aside now.")
    return "\\n".join(f"- {tip}" for tip in tips)
''')
    o.write("expenses/services/ai.py", '"""Gets saving tips from Gemini, with a demo mode that needs no key."""' + AI_HEAD.replace("import requests\nfrom django.conf import settings\n", "import requests\nfrom django.conf import settings\n\nfrom .tips import rule_tips\n") + '''def saving_tips(data):
    """Returns (tips, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(data)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return rule_tips(data), "demo"


def build_prompt(data):
    """Only totals are sent. Notes such as "Medicine" never leave our server."""
    lines = [
        f"{row['name']}: {row['total']:.0f} rupees, last month {row['previous']:.0f}, "
        f"budget {row['budget'] or 'not set'}"
        for row in data["categories"]
    ]
    return (
        "You help a college student in India to save money. "
        "Write 3 short and kind tips in simple English. "
        "Write one tip on each line and start it with '- '. "
        "Use only the numbers below. Do not give advice about loans or investments. "
        "Do not use Markdown.\\n" + "\\n".join(lines)
    )
''' + AI_CALL.rstrip("\n") + "\n")
    o.replace(V, "from .services.csv_import import", "from .services.ai import saving_tips\nfrom .services.csv_import import")
    o.replace(V, '''    form = MonthForm(request.GET or None, user=request.user)
    context = {"form": form}
    if form.is_valid():
        context["result"] = {"data": month_insights(request.user, form.cleaned_data["month"])}
''', '''    form = MonthForm(request.POST or request.GET or None, user=request.user)
    context = {"form": form}
    if form.is_valid():
        result = {"data": month_insights(request.user, form.cleaned_data["month"])}
        if request.method == "POST":
            result["tips"], result["source"] = saving_tips(result["data"])
        context["result"] = result
''')
    o.replace(T + "_result.html", '''{% for item in data.unusual %}''', '''{% if result.tips %}
<div class="card card-body mb-3">
  <h2 class="h6">
    Saving tips
    ''' + AI_BADGE.replace("SOURCE", "result.source") + '''
  </h2>
  <p class="keep-lines mb-0">{{ result.tips }}</p>
</div>
{% endif %}

{% for item in data.unusual %}''')
    o.replace(T + "insights.html", '''      {% include "expenses/_result.html" %}
''', '''      {% include "expenses/_result.html" %}
      {% if not result.tips %}
      <form method="post">
        {% csrf_token %}
        <input type="hidden" name="month" value="{{ result.data.month }}">
        <button class="btn btn-brand" type="submit">Get saving tips</button>
      </form>
      {% endif %}
''')
    o.append("expenses/static/expenses/style.css", "\n.keep-lines { white-space: pre-wrap; overflow-wrap: anywhere; }\n")


LESSON = dict(
    title="Saving tips with Gemini",
    goal="Ask Gemini for saving tips, send only totals, and use our own rules when there is no key or internet.",
    outcomes=["Keep an API key secret in .env", "Send as little private data as possible", "Handle errors with a fallback"],
    analogy="You ask a clever friend how to save money. You tell the friend the totals, but not every single thing you bought. We treat the AI in the same way.",
    concepts=AI_CONCEPTS,
    code=[("expenses/services/ai.py", "def saving_tips", 9, "Try Gemini, then demo", ["No key means demo mode.", "Demo mode uses our own rules.", "The page never crashes because of the AI."]),
          ("expenses/services/ai.py", "def ask_gemini", 9, "The API call", ["The key goes in a header, not in the address.", "`timeout` stops us from waiting forever.", "`store: False` asks Google not to keep the chat for later use."]),
          ("expenses/services/ai.py", "def build_prompt", 15, "Only totals in the prompt", ["Names of things you bought are not sent.", "We also say what the AI must not do."])],
    run=RUN, open=URL + "insights/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.", AI_KEY_STEP, "Load `.env` in settings.", "Write `services/tips.py` and `services/ai.py`.", "Add a Get saving tips button and show the source.", AI_PRIVACY_STEP],
    expected=["Without a key: tips from our rules with a Demo mode badge", "With a key: tips with a Written by Gemini AI badge", "The page works even when the internet is off"],
    mistakes=AI_MISTAKES,
    task=["Create a .env file and read it in settings.", "Write rules that give 2 or 3 saving tips.", "Write a function that asks Gemini and sends only totals.", "Show on the page which one was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "The prompt has no expense notes in it"],
    extra="Add a rule that praises the user when the total is lower than last month.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("Why do we send only totals to the AI?", "Notes can be very private, for example medicine."),
          ("Why do we call the AI only on POST?", "So opening or refreshing the page does not use the AI again.")])
code, LESSON = part(code, LESSON)
