from kit import Kit, HOST
from text import K

def code(o):
    K.ai_settings(o)
    o.write(K.S + "ai.py", '"""Suggests a first message with Gemini, with a demo mode that needs no key."""\n' + Kit.AI_HEAD.lstrip("\n") + '''

def get_message(match):
    """Returns (message, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(match)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_message(match), "demo"


def build_prompt(match):
    # No names are sent, only the skills and the common free times.
    return (
        "Write a short, friendly first message between two college students in India.\\n"
        "Purpose: ask for a free skill exchange. No money is involved.\\n"
        f"They can teach me: {', '.join(match['they_teach']) or 'nothing yet'}\\n"
        f"I can teach them: {', '.join(match['i_teach']) or 'nothing yet'}\\n"
        f"We are both free on: {', '.join(match['times']) or 'not known'}\\n"
        "Use simple English, under 60 words, plain text. Do not invent names or facts. "
        "Do not ask for a phone number or an address."
    )
''' + Kit.AI_CORE + '''

def demo_message(match):
    lines = ["Hello! I found your profile on Skill Exchange."]
    if match["they_teach"]:
        lines.append(f"I would love to learn {' and '.join(match['they_teach'])} from you.")
    if match["i_teach"]:
        lines.append(f"I can teach you {' and '.join(match['i_teach'])}.")
    if match["times"]:
        lines.append(f"We are both free on {match['times'][0].lower()}.")
    lines.append("Shall we try one session at the college library?")
    return " ".join(lines)
''')
    o.replace(K.V, "from .services.matcher import find_matches\n", "from .services.ai import get_message\nfrom .services.matcher import find_matches, score_person\n")
    o.append(K.V, '''

@login_required
def request_create(request, pk):
    me = get_object_or_404(Profile, user=request.user)
    person = get_object_or_404(open_people(request.user), pk=pk)
    match = score_person(me, person)
    context = {"person": person, "match": match}
    if request.method == "POST":
        context["message"], context["source"] = get_message(match)
    return render(request, "exchange/request_form.html", context)
''')
    K.url(o, "match_list", '''
    path("matches/<int:pk>/request/", views.request_create, name="request_create"),
''')
    o.replace(K.T + "match_list.html", "      <!-- request -->\n", '''      <a class="btn btn-brand btn-sm mt-3" href="{% url 'request_create' match.person.pk %}">Write a request</a>
''')
    K.page(o, "request_form.html", "Request", '''
<a href="{% url 'match_list' %}">Back to matches</a>
<h1 class="h3 mt-3">Write to {{ person.name }}</h1>
<p>Match score: <strong>{{ match.score }}%</strong></p>
<div class="row g-3">
  <div class="col-lg-5"><div class="card card-body">{% include "exchange/_person.html" %}</div></div>
  <div class="col-lg-7">
    <form method="post" class="card card-body">
      {% csrf_token %}
      <button class="btn btn-outline-secondary" type="submit">Suggest a message</button>
    </form>
    {% if message %}
    <div class="card card-body mt-3">
      <h2 class="h6">Suggested message {% include "exchange/_source.html" %}</h2>
      {{ message|linebreaks }}
    </div>
    {% endif %}
  </div>
</div>''')
    o.write(K.T + "_source.html", '''
<span class="badge text-bg-light border">
  {% if source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
</span>
''')

LESSON = K.L14(
    goal="Ask Gemini for a friendly first message, and use a ready sentence pattern when there is no key.",
    code=[(K.S + "ai.py", "def get_message", 9, "Try Gemini, then demo", ["No key means demo mode.", "Any network or answer problem also ends in demo mode.", "The page never crashes because of the AI."]),
          (K.S + "ai.py", *Kit.ASK_NOTE),
          (K.S + "ai.py", "def build_prompt", 12, "A clear and private prompt", ["No names or chat messages are sent.", "We set the length, language and safety rules."])],
    open=f"{HOST}/matches/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.", "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.", "Load `.env` in settings.", "Write `services/ai.py`.", "Create the request page with a Suggest a message button.", "Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details."],
    expected=["Without a key: a message with a Demo mode badge", "With a key: a message with a Written by Gemini AI badge", "The page works even when the internet is off"],
    task=["Create a .env file and read it in settings.", "Write a function that asks Gemini for a first message.", "Write a demo message for when there is no key.", "Show on the page which one was used."],
    extra="Add a dropdown to choose the language of the message.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("What is a fallback?", "A second plan used when the first one fails."),
          ("Why do we not send names to the AI?", "They are private and the AI does not need them.")])
