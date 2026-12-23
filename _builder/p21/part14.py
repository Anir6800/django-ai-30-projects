import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "donors/views.py"
    kit.gemini(o, "Writes a polite request message with Gemini, with a demo mode that needs no key.", '''
def get_message(need):
    """Returns (message, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(need)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_message(need), "demo"


def build_prompt(need):
    # We never send names, phone numbers or details about donors.
    return (
        "Write a short, polite message in simple English. It asks a donor for blood.\\n"
        f"Blood group of the patient: {need.blood_group}\\n"
        f"Units: {need.units}\\n"
        f"Needed by: {need.needed_by:%d %B %Y}\\n"
        "Under 70 words. No pressure, no payment and no medical advice. "
        "Say that it is fine to say no, and that the blood bank will check the donor. "
        "Use plain text without Markdown."
    )
''', '''
def demo_message(need):
    """A ready-made letter with the facts filled in. No AI is used."""
    bags = "1 unit" if need.units == 1 else f"{need.units} units"
    return (
        f"Hello, a patient with blood group {need.blood_group} needs {bags} of blood "
        f"by {need.needed_by:%d %B %Y}. Would you be able to help? "
        "It is completely fine to say no. The blood bank will do its own check first. Thank you."
    )
''')
    o.replace(V, "from .services.matching", "from .services.ai import get_message\nfrom .services.matching")
    o.replace(V, '''"map_data": match_map(need, matches)}
''', '''"map_data": match_map(need, matches)}
    if request.method == "POST":
        context["message"], context["message_source"] = get_message(need)
''')
    o.replace("@T@need_detail.html", '''    <h2 class="h5">{{ matches|length }}''', '''    <div class="card card-body mb-3">
      <h2 class="h6">
        Request message
        {% if message %}''' + kit.SOURCE.replace("@v@", "message_source") + '''{% endif %}
      </h2>
      {% if message %}{{ message|linebreaks }}{% endif %}
      <form method="post">
        {% csrf_token %}
        <button class="btn btn-brand btn-sm" type="submit">Write a message</button>
      </form>
    </div>
    <h2 class="h5">{{ matches|length }}''')

LESSON = k.t(dict(
    title="Connect the Gemini AI",
    goal="Ask Gemini to write a polite request message, and use a ready-made letter when there is no key or internet.",
    outcomes=["Keep an API key secret in .env", "Call an AI API from Python", "Handle errors with a fallback"],
    analogy="Calling an API is like asking a good letter writer for help. If the writer is not at home, you use a printed form, which is our demo mode.",
    concepts=[("API key", "A password for a service. Never put it in code or on GitHub."),
              ("Prompt", "The instruction we send to the AI. Clear prompts give better answers."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    code=[("donors/services/ai.py", "def get_message", 9, "Try Gemini, then demo", ["No key means demo mode.", "Any network or answer problem also ends in demo mode.", "The page never crashes because of the AI."]),
          ("donors/services/ai.py", "def ask_gemini", 9, "The API call", ["The key goes in a header, not in the address.", "`timeout` stops us from waiting forever.", "`store: False` asks Google not to keep the chat for later use."]),
          ("donors/services/ai.py", "def build_prompt", 12, "A clear and private prompt", ["We never send a name or a phone number.", "We ask for no pressure, no payment and no medical advice."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/needs/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.", "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.", "Load `.env` in settings.", "Write `services/ai.py`.", "Add the Write a message button.", "Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details."],
    expected=["Without a key: a ready-made message with a Demo mode badge", "With a key: a message with a Written by Gemini AI badge", "The page works even when the internet is off"],
    mistakes=[("Demo mode is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
              ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
              ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")],
    task=["Create a .env file and read it in settings.", "Write a function that asks Gemini for a polite message.", "Write a ready-made message for when there is no key.", "Show on the page which one was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
    extra="Let the user choose the language: English, Hindi or Gujarati.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("What is a fallback?", "A second plan used when the first one fails."),
          ("Does the AI choose the donor?", "No. Our own Python rules choose. The AI only writes a message.")]))
