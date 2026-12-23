from kit import Kit, HOST
from text import K

def code(o):
    K.ai_settings(o)
    o.write(K.S + "ai.py", '"""Short motivation and tips with Gemini, with a demo mode that needs no key."""\n' + Kit.AI_HEAD.lstrip("\n") + '''
# Words that do not belong in this app. An answer with one of them is not shown.
NOT_ALLOWED = ["calorie", "weight loss", "lose weight", "losing weight", "burn fat", "belly fat",
               "diet", "skinny", "no pain", "push through"]


def get_tips(profile):
    """Returns (text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return check(ask_gemini(build_prompt(profile))), "gemini"
        except (requests.RequestException, ValueError) as error:
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_tips(profile), "demo"


def check(text):
    if any(word in text.lower() for word in NOT_ALLOWED):
        raise ValueError("Answer not suitable")
    return text


def build_prompt(profile):
    # Sore areas are health data. They are never sent.
    return (
        "Write one friendly sentence of motivation and three short tips for a weekly "
        "movement plan.\\n"
        f"Goal: {profile.get_goal_display()}. Level: {profile.get_level_display()}. "
        f"{profile.days} days a week, {profile.minutes} minutes a day.\\n"
        "Rules: simple English, under 90 words, plain text, each tip on its own line. "
        "Say that rest and skipping a day are fine. Do not write about weight, body "
        "shape, food or medicine. Give no medical advice and make no promises."
    )
''' + Kit.AI_CORE + '''

GOAL_TIPS = {
    "general": "Choose a fixed time, for example after your last class.",
    "strength": "Move slowly. A slow, clean movement is better than many fast ones.",
    "stamina": "Go at a speed where you can still talk in full sentences.",
    "flexibility": "Stretch only until you feel a light pull, never pain.",
}


def demo_tips(profile):
    """Ready sentences, chosen by goal."""
    return "\\n".join([
        f"{profile.minutes} minutes is a good start, and every bit of movement counts.",
        f"- {GOAL_TIPS[profile.goal]}",
        "- Keep some water near you and wear shoes that do not slip.",
        "- Missed a day? Just continue with the next one. Rest is part of the plan.",
    ])
''')
    V = K.V
    o.replace(V, "from .services.planner import", "from .services.ai import get_tips\nfrom .services.planner import")
    o.replace(V, '''        "total": len(exercises),
    }
    return render(request, "fitness/planner.html", context)
''', '''        "total": len(exercises),
    }
    if request.method == "POST":
        context["tips"], context["source"] = get_tips(profile)
    return render(request, "fitness/planner.html", context)
''')
    o.replace(K.T + "planner.html", "<!-- actions -->\n", '''<form method="post" class="mb-3">
  {% csrf_token %}
  <button class="btn btn-brand" type="submit">Get tips for my week</button>
</form>
{% if tips %}{% include "fitness/_tips.html" %}{% endif %}
''')
    o.write(K.T + "_tips.html", '''
<div class="card card-body mb-3">
  <h2 class="h6">Tips for your week
    <span class="badge text-bg-light border">
      {% if source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
    </span></h2>
  {{ tips|linebreaks }}
</div>
''')

LESSON = K.L14(
    goal="Ask Gemini for short, kind motivation and tips, and use ready sentences when there is no key.",
    code=[(K.S + "ai.py", "def get_tips", 8, "Try Gemini, then demo", ["No key means demo mode.", "`check` stops answers with words that do not belong here."]),
          (K.S + "ai.py", *Kit.ASK_NOTE),
          (K.S + "ai.py", "def build_prompt", 13, "A clear and private prompt", ["Sore areas are never sent to the AI.", "The rules forbid weight, food and medical advice."])],
    open=f"{HOST}/planner/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.", "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.", "Load `.env` in settings.", "Write `services/ai.py` with a word check.", "Add the Get tips for my week button.", "Privacy: on the free plan, Google may use what you send. Never send health data or names."],
    expected=["Without a key: tips with a Demo mode badge", "With a key: tips with a Written by Gemini AI badge", "The plan itself is always made by our own rules"],
    task=["Create a .env file and read it in settings.", "Write a function that asks Gemini for tips.", "Do not send sore areas to the AI.", "Show ready tips when there is no key or the answer is not suitable."],
    extra="Add a dropdown to choose the language of the tips.",
    quiz=[("Why does the AI not choose the exercises?", "Our rules can be tested. An AI answer could ignore a sore knee."),
          ("Why do we check the answer?", "The AI can ignore our rules, so we look for words we do not want."),
          ("Why are sore areas not sent?", "They are health data and the AI does not need them for general tips.")])
