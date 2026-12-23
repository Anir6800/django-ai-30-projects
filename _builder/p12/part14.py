from kit import Kit, HOST
from text import K

def code(o):
    K.ai_settings(o)
    o.write(K.S + "ai.py", '"""Writes a first invite message with Gemini, with a demo mode that needs no key."""\n' + Kit.AI_HEAD.lstrip("\n") + '''

def get_message(idea, match):
    """Returns (message, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(idea, match)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_message(idea, match), "demo"


def build_prompt(idea, match):
    # No names and no contact details are sent, only the idea and the shared points.
    return (
        "Write a short, friendly message from one college student to another in India.\\n"
        f"Purpose: invite the student to join the project '{idea.title}'.\\n"
        f"About the project: {idea.summary[:400]}\\n"
        f"Skills we hope they bring: {', '.join(match['covers'])}\\n"
        f"Same interests: {', '.join(match['shared_interests']) or 'none'}\\n"
        "Use simple English, under 70 words, plain text. Do not invent names or facts."
    )
''' + Kit.AI_CORE + '''

def demo_message(idea, match):
    lines = [
        f"Hello! I am building a project called {idea.title}.",
        f"We still need someone who knows {', '.join(match['covers'])}, and your profile fits well.",
    ]
    if match["shared_interests"]:
        lines.append(f"We are both interested in {', '.join(match['shared_interests'])}.")
    if match["shared_days"]:
        lines.append(f"We are both free on {', '.join(match['shared_days'])}.")
    lines.append("Would you like to join a short meeting to talk about it?")
    return " ".join(lines)
''')
    o.replace(K.V, "from .services.matcher import rank_people, suggest_team\n", "from .services.ai import get_message\nfrom .services.matcher import rank_people, score_person, suggest_team\n")
    o.append(K.V, '''

@login_required
def invite(request, pk, profile_pk):
    idea = get_object_or_404(ProjectIdea, pk=pk, owner=request.user)
    owner = get_object_or_404(Profile, user=request.user)
    person = get_object_or_404(Profile.objects.exclude(user=request.user), pk=profile_pk, is_open=True)
    match = score_person(person, owner, idea.missing_skills())
    context = {"idea": idea, "person": person, "match": match}
    if request.method == "POST":
        context["message"], context["source"] = get_message(idea, match)
    return render(request, "teams/invite.html", context)
''')
    K.url(o, "matches", '''
    path("ideas/<int:pk>/invite/<int:profile_pk>/", views.invite, name="invite"),
''')
    o.replace(K.T + "matches.html", "      <!-- invite -->\n", '''      <a class="btn btn-brand btn-sm mt-3" href="{% url 'invite' idea.pk match.person.pk %}">Write an invite</a>
''')
    K.page(o, "invite.html", "Invite", '''
<a href="{% url 'matches' idea.pk %}">Back to matches</a>
<h1 class="h3 mt-3">Invite {{ person.name }}</h1>
<p>For your idea <strong>{{ idea.title }}</strong>. Match score: {{ match.score }}%.</p>
<div class="row g-3">
  <div class="col-lg-5"><div class="card card-body">{% include "teams/_person.html" %}</div></div>
  <div class="col-lg-7">
    <form method="post" class="card card-body">
      {% csrf_token %}
      <button class="btn btn-outline-secondary" type="submit">Suggest a message</button>
    </form>
    {% if message %}
    <div class="card card-body mt-3">
      <h2 class="h6">Suggested message {% include "teams/_source.html" %}</h2>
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
    goal="Ask Gemini for a friendly invite message, and use a ready sentence pattern when there is no key.",
    code=[(K.S + "ai.py", "def get_message", 9, "Try Gemini, then demo", ["No key means demo mode.", "Any network or answer problem also ends in demo mode.", "The page never crashes because of the AI."]),
          (K.S + "ai.py", *Kit.ASK_NOTE),
          (K.S + "ai.py", "def build_prompt", 11, "A clear and private prompt", ["No names, phone numbers or emails are sent.", "We set the length, language and format."])],
    open=f"{HOST}/ideas/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.", "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.", "Load `.env` in settings.", "Write `services/ai.py`.", "Create the invite page with a Suggest a message button.", "Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details."],
    expected=["Without a key: a message with a Demo mode badge", "With a key: a message with a Written by Gemini AI badge", "The page works even when the internet is off"],
    task=["Create a .env file and read it in settings.", "Write a function that asks Gemini for an invite message.", "Write a demo message for when there is no key.", "Show on the page which one was used."],
    extra="Add a dropdown to choose a formal or friendly tone.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("What is a fallback?", "A second plan used when the first one fails."),
          ("Why do we not send the student's name or contact to the AI?", "They are private and the AI does not need them.")])
