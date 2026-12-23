import kit
from text import k

def code(o):
    o = k.ops(o)
    V = "travel/views.py"
    kit.gemini(o, "The day plan from Gemini, with a demo mode that needs no key.", '''
def make_plan(trip):
    """Returns (plan, source). Gemini chooses the places, and our planner checks every stop."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_for_plan(trip), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    plan = plan_trip(trip)
    return {**plan, "tips": demo_tips(trip.city, plan["stops"])}, "demo"


def ask_for_plan(trip):
    places = list(trip.places())
    if not places:
        raise ValueError("There is no place to choose from")
    answer = json.loads(ask_gemini(build_prompt(trip, places)))
    order, tips = read_plan(answer, places)
    plan = follow_order(trip, order)
    if not plan["stops"]:
        raise ValueError("No stop of this plan is possible")
    chosen = {place.pk for place in order}
    plan["skipped"] += [{"name": place.name, "reason": "Gemini did not choose it"}
                        for place in places if place.pk not in chosen]
    return {**plan, "tips": tips}


def build_prompt(trip, places):
    # We never send the user's name, the date or the start point.
    lines = [
        f"Number {place.pk}: {place.name}, {place.get_interest_display()}, ticket Rs {place.ticket}, "
        f"open {place.opens:%H:%M} to {place.closes:%H:%M}, visit {place.visit_minutes} minutes, "
        f"position {place.lat}, {place.lng}"
        for place in places
    ]
    return (
        f"You are a local guide in {trip.city}, India. Plan one good day.\\n"
        f"Time: {trip.start_time:%H:%M} to {trip.end_time:%H:%M}. "
        f"Budget for tickets and travel: Rs {trip.budget}.\\n"
        "Use only these places:\\n" + "\\n".join(lines) + "\\n"
        "Choose places and put them in a good order. Think about opening hours, short travel, "
        "a mix of interests, and evening places at the end. For each stop, write one short "
        "reason in simple English. Then write 4 short tips. Do not invent places or prices."
    )


def read_plan(answer, places):
    """Never trust an AI answer: unknown and repeated places are left out."""
    left = {place.pk: place for place in places}
    order = []
    try:
        for stop in answer["stops"]:
            place = left.pop(stop["place"], None)
            if place:
                place.why = str(stop["why"])[:200]
                order.append(place)
        tips = [str(tip)[:300] for tip in answer["tips"]][:4]
    except (KeyError, TypeError) as error:
        raise ValueError("The answer has a wrong shape") from error
    return order, "\\n".join(tips)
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
    A = "travel/services/ai.py"
    o.replace(A, "import logging\n", "import json\nimport logging\n")
    o.replace(A, "logger = logging", "from .planner import follow_order, plan_trip\n\nlogger = logging")
    o.replace(A, 'v1beta/interactions"\n', '''v1beta/interactions"
# The exact shape of the answer that we want.
STOP = {"type": "object", "required": ["place", "why"],
        "properties": {"place": {"type": "integer"}, "why": {"type": "string"}}}
SCHEMA = {"type": "object", "required": ["stops", "tips"], "properties": {
    "stops": {"type": "array", "items": STOP},
    "tips": {"type": "array", "items": {"type": "string"}},
}}
''')
    o.replace(A, '''        json={"model": settings.GEMINI_MODEL, "input": prompt, "store": False},
''', '''        json={"model": settings.GEMINI_MODEL, "input": prompt, "store": False,
              "response_format": {
                  "type": "text", "mime_type": "application/json", "schema": SCHEMA}},
''')
    P = "travel/services/planner.py"
    o.replace(P, "def summary(", '''def follow_order(trip, places):
    """Walks through the places in this order. A stop that breaks a limit is left out."""
    here, now = (trip.start_lat, trip.start_lng), to_minutes(trip.start_time)
    money, end = trip.budget, to_minutes(trip.end_time)
    stops, skipped = [], []
    for place in places:
        stop = visit(place, here, now)
        reason = problem(stop, money, end)
        if reason:
            skipped.append({"name": place.name, "reason": reason})
            continue
        stops.append(stop)
        here, now = (place.lat, place.lng), stop["leave"]
        money -= stop["cost"]
    return {**summary(stops, [], money, trip.budget, end), "skipped": skipped}


def summary(''')
    o.replace(P, '''"ticket": place.ticket, "fare": stop["fare"],
''', '''"ticket": place.ticket, "fare": stop["fare"],
        "why": getattr(place, "why", "The first place you can enter from here"),
''')
    o.replace(V, "from .services.planner import plan_trip\n", "")
    o.replace(V, "from .services.maps", "from .services.ai import make_plan\nfrom .services.maps")
    o.replace(V, '''        plan = plan_trip(trip)
        context["result"] = plan
''', '''        plan, source = make_plan(trip)
        context["result"] = {**plan, "source": source}
''')

LESSON = k.t(dict(
    title="Gemini makes the day plan",
    goal="Let Gemini choose the places and their order, and check every stop with our own planner.",
    outcomes=["Send a clear prompt and get JSON back", "Check an AI answer before you use it", "Fall back to our own planner without a key"],
    analogy="Gemini is like a clever friend who suggests a day out. You still look at the clock, the ticket prices and your wallet before you say yes.",
    concepts=[("Structured output", "We send a schema, so the AI answers with JSON and not with a long text."),
              ("Validation", "Checking the answer. An AI can make mistakes with time and money."),
              ("Fallback", "Our planner from Part 13 makes the plan when there is no key or no internet.")],
    code=[("travel/services/ai.py", "def ask_for_plan", 14, "Ask, read, check", ["Gemini gives the order. `follow_order` does the real time and money sums.", "If no stop is possible, we use our own planner."]),
          ("travel/services/ai.py", "def read_plan", 12, "Never trust the answer", ["`pop` allows each place only once.", "A place that is not in our list is ignored."]),
          ("travel/services/planner.py", "def follow_order", 14, "Check every stop", ["The same three limits as before: closing time, end time and money.", "A stop that breaks a limit is left out with a reason."])],
    run=kit.SERVE, open="http://127.0.0.1:8000/trips/add/",
    build=["Install `requests` and `python-dotenv`.", "Copy `.env.example` to `.env`.", "Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.", "Load `.env` in settings.", "Write `services/ai.py` with the prompt and the schema.", "Add `follow_order` to `services/planner.py`.", "Show the reasons and tips in `_plan.html`.", "Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details."],
    expected=["Without a key: a plan from our own planner with the label Demo answer", "With a key: a plan with the label Gemini answer and a reason for every stop", "The cost never goes over the budget, even if the AI makes a mistake"],
    mistakes=[("Demo answer is still showing with a key", "The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal."),
              ("`404` from Gemini", "The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`."),
              ("The key was uploaded to GitHub", "Delete that key in Google AI Studio immediately and make a new one.")],
    task=["Create a .env file and read it in settings.", "Ask Gemini to choose places and give a reason for each one.", "Check time and money for every stop in Python.", "Use your own planner when there is no key.", "Show on the page which one was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "A wrong AI answer never breaks the budget"],
    extra="Ask Gemini to also suggest one local dish for the day.",
    quiz=[("Why do we check the plan again in Python?", "An AI can make mistakes with time and money."),
          ("What does the schema do?", "It tells the AI the exact shape of the JSON answer."),
          ("Why do we not send the start point to the AI?", "It may show where the user lives.")]))
