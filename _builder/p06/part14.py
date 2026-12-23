from common import AI_CONCEPTS, AI_CORE, AI_MISTAKES, PHOTO_PART, ai_build, ai_settings, lesson
from text import P

T = "plantcare/templates/plantcare/"

def code(o):
    V = "plantcare/views.py"
    ai_settings(o)
    o.write("plantcare/services/ai.py", '''
"""A second look at the leaf by Gemini, with a demo mode that needs no key."""
import base64
import json
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
SCHEMA = {
    "type": "object",
    "properties": {
        "leaf_visible": {"type": "boolean"},
        "possible_problem": {"type": "string"},
        "reason": {"type": "string"},
        "first_steps": {"type": "string"},
    },
    "required": ["leaf_visible", "possible_problem", "reason", "first_steps"],
}


def get_advice(leaf, result, diseases):
    """Returns (advice text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            question = {"type": "text", "text": build_prompt(leaf.crop.name)}
            answer = ask_gemini([question, photo_part(leaf.photo)], SCHEMA)
            return read_opinion(json.loads(answer)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_advice(result, diseases), "demo"


def build_prompt(crop):
    return (
        f"The photo should show a leaf of this crop: {crop}. "
        "Name one possible problem, or write 'no visible problem'. "
        "Give the reason you see in the photo and safe first steps, in simple English. "
        "Do not name chemicals or doses. Do not say that you are certain. "
        "If you cannot see a leaf, set leaf_visible to false."
    )


def read_opinion(data):
    texts = ["possible_problem", "reason", "first_steps"]
    if not isinstance(data, dict) or not all(isinstance(data.get(key), str) for key in texts):
        raise ValueError("Unexpected answer")
    if data.get("leaf_visible") is not True:
        return "The AI cannot see a clear leaf in this photo. Please take a new one."
    return (
        f"Possible problem: {data['possible_problem']}\\n"
        f"Reason: {data['reason']}\\n"
        f"First steps: {data['first_steps']}"
    )[:1500]


def demo_advice(result, diseases):
    """No AI here: the text comes from the colour check and our own disease list."""
    if result["sign"] == "unclear":
        return "Take a new photo first. One leaf should fill most of the photo."
    if result["sign"] == "none":
        return "Look at the plant again after 3 days and compare it with today's photo."
    lines = ["Keep this plant away from healthy plants if you can, and watch it every day."]
    lines += [f"If it is {disease.name}: {disease.care}" for disease in diseases[:3]]
    lines.append("Show the photo to an agriculture expert before you treat the plant.")
    return "\\n".join(lines)
''' + PHOTO_PART + AI_CORE)
    o.replace(V, "from .services.leaf_colours", "from .services.ai import get_advice\nfrom .services.leaf_colours")
    o.replace(V, '''    context = {"leaf": leaf, "result": result, "diseases": diseases}
''', '''    advice, source = get_advice(leaf, result, diseases)
    result = {**result, "advice": advice, "advice_source": source}
    context = {"leaf": leaf, "result": result, "diseases": diseases}
''')
    o.append(T + "_result.html", '''<div class="card card-body mt-3">
  <h2 class="h6">
    What to do next
    <span class="badge text-bg-light border">
      {% if result.advice_source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
    </span>
  </h2>
  {{ result.advice|linebreaks }}
</div>
''')
    o.replace(T + "leaf_detail.html", '''Check this leaf</button>
''', '''Check this leaf</button>
        <div class="form-text">With a Gemini key, this sends the photo to Google. Demo mode sends nothing.</div>
''')

LESSON = lesson(
    title="A second look with Gemini AI",
    goal="Ask Gemini to look at the leaf photo, and use our own care tips when there is no key or internet.",
    outcomes=["Send a photo to an AI API", "Ask for the answer as JSON", "Handle errors with a fallback"],
    analogy="After your own first look, you send the photo to a friend who knows many plants. His answer helps, but he is not at the field, so he can also be wrong.",
    concepts=AI_CONCEPTS,
    code=[("plantcare/services/ai.py", "def get_advice", 11, "Try Gemini, then demo", ["The question and the photo travel together.", "No key, no internet or a strange answer all end in demo mode."]),
          ("plantcare/services/ai.py", "def build_prompt", 9, "A careful prompt", ["We ask for a possible problem, not a final answer.", "We do not allow chemicals or doses, because a wrong dose is dangerous."]),
          ("plantcare/services/ai.py", "def photo_part", 5, "The photo as text", ["JSON can hold only text, so the photo becomes base64 text.", "We send the small clean copy, not the original."])],
    open="http://127.0.0.1:8000/leaves/",
    build=ai_build(P, "Show the advice in `_result.html`."),
    expected=["Without a key: tips from our own disease list with a Demo mode badge", "With a key: a possible problem, a reason and first steps with a Written by Gemini AI badge", "The colour result stays the same in both cases"],
    mistakes=AI_MISTAKES,
    task=["Create a .env file and read it in settings.", "Send the leaf photo and a question to Gemini.", "Write a demo answer from your own disease list.", "Show on the page which one was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
    extra="Ask Gemini to answer in Hindi or another language when the user chooses it.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("Why do we forbid chemicals and doses in the prompt?", "The AI can be wrong, and a wrong chemical can harm people and crops."),
          ("What does demo mode use for its tips?", "The colour result and the care text in our own database.")])
