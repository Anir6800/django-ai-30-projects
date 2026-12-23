import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "travel/views.py"
    kit.gemini(o, "Travel tips from Gemini, with a demo mode that needs no key.", '''
def get_tips(city, stops):
    """Returns (tips, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(city, stops)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_tips(city, stops), "demo"


def build_prompt(city, stops):
    # We send place names and times. We never send the user's name, date or start point.
    lines = [f"{stop['enter']} to {stop['leave']}: {stop['name']}" for stop in stops]
    return (
        f"You are a friendly local guide in {city}, India.\\n"
        "Here is a one-day plan:\\n" + "\\n".join(lines) + "\\n"
        "Give 4 short, practical tips in simple English, under 120 words. "
        "Do not invent prices or timings. Use plain text without Markdown."
    )
''', '''
TIPS = {
    "Religious places": "Wear clothes that cover your shoulders and knees, and be ready to remove your shoes.",
    "Nature and views": "Carry water and a cap. Early morning or evening light is best for photos.",
    "Food": "Choose busy stalls where food is cooked fresh in front of you.",
    "Shopping": "Ask the price at two or three shops before you buy.",
    "History": "Take a local guide or read the boards. The story makes the place interesting.",
    "Art and museums": "Ask at the ticket counter about student discounts and photo rules.",
}


def demo_tips(city, stops):
    """Ready-made tips for the kinds of places in the plan. No AI is used."""
    if not stops:
        return "Your plan has no stops yet. Try more time, more money or more interests."
    tips = [f"Tips for your day in {city}:", f"Start on time, because {stops[0]['name']} is your first stop."]
    kinds = dict.fromkeys(stop["interest"] for stop in stops)  # keeps the order, removes repeats
    tips += [TIPS[kind] for kind in kinds]
    return "\\n".join(tips)
''')
    o.replace(V, "from .services.maps", "from .services.ai import get_tips\nfrom .services.maps")
    o.replace(V, '''        context["result"] = plan
''', '''        tips, source = get_tips(trip.city, plan["stops"])
        context["result"] = {**plan, "tips": tips, "tips_source": source}
''')
    o.append("@T@_plan.html", '''<div class="card card-body mt-3">
  <h3 class="h6">
    Travel tips
    ''' + kit.SOURCE.replace("@v@", "result.tips_source") + '''
  </h3>
  {{ result.tips|linebreaks }}
</div>
''')

LESSON = k.t(dict(
    title="Connect the Gemini AI",
    goal="Ask Gemini for travel tips, and use ready-made tips when there is no key or internet.",
    outcomes=["Keep an API key secret in .env", "Call an AI API from Python", "Handle errors with a fallback"],
    analogy="Calling an API is like phoning a friend who lives in that city. If nobody picks up, you open your own notes, which is our demo mode.",
    concepts=[("API key", "A password for a service. Never put it in code or on GitHub."),
              ("Prompt", "The instruction we send to the AI. Clear prompts give better answers."),
              ("Fallback", "A second plan that keeps the app working when the first one fails.")],
    code=[("travel/services/ai.py", "def get_tips", 9, "Try Gemini, then demo", ["No key means demo mode.", "Any network or answer problem also ends in demo mode.", "The page never crashes because of the AI."]),
          ("travel/services/ai.py", "def ask_gemini", 9, "The API call", ["The key goes in a header, not in the address.", "`timeout` stops us from waiting forever.", "`store: False` asks Google not to keep the chat for later use."]),
          ("travel/services/ai.py", "def build_prompt", 10, "A clear and private prompt", ["We send only place names and times.", "We ask the AI not to invent prices."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/trips/add/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.", "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.", "Load `.env` in settings.", "Write `services/ai.py`.", "Show the tips in `_plan.html`.", "Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details."],
    expected=["Without a key: ready-made tips with a Demo mode badge", "With a key: tips with a Written by Gemini AI badge", "The page works even when the internet is off"],
    mistakes=[("Demo mode is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
              ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
              ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")],
    task=["Create a .env file and read it in settings.", "Write a function that asks Gemini for travel tips.", "Write ready-made tips for when there is no key.", "Show on the page which one was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
    extra="Change the prompt so the tips also suggest one local dish.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("What is a fallback?", "A second plan used when the first one fails."),
          ("Why do we not send the start point to the AI?", "It may show where the user lives.")]))
