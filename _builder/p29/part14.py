from common import AI_CONCEPTS, AI_CORE, AI_MISTAKES, PHOTO_PART, ai_build, ai_settings, lesson
from text import P

T = "plantid/templates/plantid/"

def code(o):
    V = "plantid/views.py"
    ai_settings(o)
    o.write("plantid/services/ai.py", '''
"""A second opinion by Gemini, with a demo mode that needs no key."""
import base64
import json
import logging

import requests
from django.conf import settings

from .identify import NAMES

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
SCHEMA = {
    "type": "object",
    "properties": {
        "leaf_visible": {"type": "boolean"},
        "possible_plant": {"type": "string"},
        "reason": {"type": "string"},
        "similar_plant": {"type": "string"},
    },
    "required": ["leaf_visible", "possible_plant", "reason", "similar_plant"],
}
PROMPT = (
    "Look at the leaf in this photo. Which common plant in India can it be? "
    "Give the name, the reason that you see in the photo and one similar plant. "
    "Use simple English. Do not say that you are certain. "
    "Do not say that the plant is safe to eat or useful as medicine. "
    "If you cannot see a leaf, set leaf_visible to false."
)


def get_opinion(leaf, matches):
    """Returns (text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            question = {"type": "text", "text": PROMPT}
            answer = ask_gemini([question, photo_part(leaf.photo)], SCHEMA)
            return read_opinion(json.loads(answer)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_opinion(matches), "demo"


def read_opinion(data):
    """AI answers can have another shape, so we check them first."""
    texts = ["possible_plant", "reason", "similar_plant"]
    if not isinstance(data, dict) or not all(isinstance(data.get(key), str) for key in texts):
        raise ValueError("Unexpected answer")
    if data.get("leaf_visible") is not True:
        return "The AI cannot see a clear leaf in this photo. Please take a new one."
    return (
        f"Possible plant: {data['possible_plant']}\\n"
        f"Reason: {data['reason']}\\n"
        f"Also compare with: {data['similar_plant']}"
    )[:1500]


def demo_opinion(matches):
    """No AI here: we show how the two closest plants are different."""
    if len(matches) < 2:
        return "Answer more questions first. Then we can compare the closest plants."
    first, second = matches[0]["plant"], matches[1]["plant"]
    lines = []
    for key, name in NAMES.items():
        if getattr(first, key) != getattr(second, key):
            one = getattr(first, f"get_{key}_display")().lower()
            two = getattr(second, f"get_{key}_display")().lower()
            lines.append(f"Check the {name}. {first.name}: {one}. {second.name}: {two}.")
    if not lines:
        lines = [f"{first.name} and {second.name} have the same leaf facts. Compare the flowers."]
    return "\\n".join(lines)
''' + PHOTO_PART + AI_CORE)
    o.replace(V, "from .services.identify", "from .services.ai import get_opinion\nfrom .services.identify")
    o.replace(V, '''    result = {"leaf_colour": colour, "confidence": get_confidence(matches)}
''', '''    opinion, source = get_opinion(leaf, matches)
    result = {
        "leaf_colour": colour, "confidence": get_confidence(matches),
        "opinion": opinion, "opinion_source": source,
    }
''')
    o.replace(T + "result.html", '''{% include "plantid/_safety_note.html" %}
''', '''<div class="card card-body mt-3">
  <h2 class="h6">
    Second opinion
    <span class="badge text-bg-light border">
      {% if result.opinion_source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
    </span>
  </h2>
  {{ result.opinion|linebreaks }}
</div>
{% include "plantid/_safety_note.html" %}
''')
    o.replace(T + "leaf_detail.html", '''Find the plant</button>
''', '''Find the plant</button>
        <div class="form-text">With a Gemini key, this sends the photo to Google. Demo mode sends nothing.</div>
''')

LESSON = lesson(
    title="A second opinion from Gemini AI",
    goal="Ask Gemini to look at the leaf photo, and compare the two closest plants ourselves when there is no key or internet.",
    outcomes=["Send a photo to an AI API", "Ask for the answer as JSON", "Handle errors with a fallback"],
    analogy="For a big decision you ask two people. Our points are the first opinion and Gemini is the second. If they do not agree, look at the plant again.",
    concepts=AI_CONCEPTS,
    code=[("plantid/services/ai.py", "def get_opinion", 11, "Try Gemini, then demo", ["The question and the photo travel together.", "No key, no internet or a strange answer all end in demo mode."]),
          ("plantid/services/ai.py", "PROMPT = (", 7, "A careful prompt", ["We ask for a possible plant, not a certain one.", "The AI must not say that a plant is safe to eat."]),
          ("plantid/services/ai.py", "    for key, name in NAMES", 5, "Demo mode: find the differences", ["We compare the five facts of the two closest plants.", "The user knows exactly what to check on the real leaf."])],
    open="http://127.0.0.1:8000/leaves/",
    build=ai_build(P, "Show the opinion in `result.html`."),
    expected=["Without a key: the differences between the two closest plants with a Demo mode badge", "With a key: a possible plant, a reason and a similar plant with a Written by Gemini AI badge", "The points stay the same in both cases"],
    mistakes=AI_MISTAKES,
    task=["Create a .env file and read it in settings.", "Send the leaf photo and a question to Gemini.", "Write a demo answer that compares the two closest plants.", "Show on the page which one was used."],
    done=["The page works without a key", ".env is listed in .gitignore", "Turning off the internet does not crash the page"],
    extra="Show a warning when Gemini and the points name different plants.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("Why do we not ask the AI if a plant can be eaten?", "The AI can be wrong, and a wrong plant can be poisonous."),
          ("What does demo mode use for its text?", "The leaf facts of the two closest plants in our own list.")])
