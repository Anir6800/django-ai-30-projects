from common import AI_CONCEPTS, AI_CORE, AI_MISTAKES, PHOTO_PART, ai_build, ai_settings, lesson
from text import P

T = "lostfound/templates/lostfound/"

def code(o):
    V = "lostfound/views.py"
    ai_settings(o)
    o.append("lostfound/services/photos.py", '''

def main_colour(photo):
    """The most common colour name in the middle of the photo."""
    names = {
        "black": (30, 30, 30), "white": (245, 245, 245), "grey": (140, 140, 140),
        "red": (200, 35, 40), "green": (40, 130, 60), "blue": (40, 85, 180),
        "yellow": (240, 200, 40), "brown": (110, 70, 40), "pink": (235, 130, 170),
    }
    w, h = photo.size
    middle = photo.crop((w * 3 // 8, h * 3 // 8, w * 5 // 8, h * 5 // 8)).resize((20, 20))
    data = middle.tobytes()
    votes = Counter()
    for i in range(0, len(data), 3):
        r, g, b = data[i:i + 3]
        votes[min(names, key=lambda n: math.dist(names[n], (r, g, b)))] += 1
    return votes.most_common(1)[0][0]
''')
    o.replace("lostfound/services/photos.py", "from io import BytesIO\n", "import math\nfrom collections import Counter\nfrom io import BytesIO\n")
    o.write("lostfound/services/ai.py", '''
"""Suggests item details from a photo with Gemini, or with a demo mode that needs no key."""
import base64
import json
import logging

import requests
from django.conf import settings

from lostfound.models import CATEGORIES, COLOURS

from .photos import main_colour, open_photo

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
PROMPT = (
    "This photo shows a lost or found item. Choose its category and main colour. "
    "Describe the item in simple English, in 2 short sentences. Mention marks and stickers. "
    "Do not repeat names, phone numbers or card numbers that you see in the photo."
)
SCHEMA = {
    "type": "object",
    "properties": {
        "category": {"type": "string", "enum": [key for key, _ in CATEGORIES]},
        "colour": {"type": "string", "enum": [key for key, _ in COLOURS]},
        "description": {"type": "string"},
    },
    "required": ["category", "colour", "description"],
}


def describe_photo(item):
    """Returns (details, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            question = {"type": "text", "text": PROMPT}
            answer = ask_gemini([question, photo_part(item.photo)], SCHEMA)
            return check_details(json.loads(answer)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_details(item), "demo"


def check_details(details):
    """AI answers can be wrong, so we accept only the values that our form knows."""
    if (not isinstance(details, dict)
            or details.get("category") not in dict(CATEGORIES)
            or details.get("colour") not in dict(COLOURS)
            or not str(details.get("description") or "").strip()):
        raise ValueError("Unexpected answer")
    details["description"] = str(details["description"]).strip()[:500]
    return {key: details[key] for key in SCHEMA["required"]}


def demo_details(item):
    """No AI here: Pillow reads the main colour and the rest comes from the form."""
    with item.photo.open("rb") as file:
        colour = main_colour(open_photo(file))
    name = dict(COLOURS)[colour].lower()
    text = f"{item.title}. The main colour in the photo is {name}. Add marks, stickers or the brand here."
    return {"category": item.category, "colour": colour, "description": text}
''' + PHOTO_PART + AI_CORE)
    o.replace(V, "from .services.matcher import find_matches\n", "from .services.ai import describe_photo\nfrom .services.matcher import find_matches\n")
    o.replace(V, "from django.shortcuts import get_object_or_404, redirect, render\n", "from django.shortcuts import get_object_or_404, redirect, render\nfrom django.views.decorators.http import require_POST\n")
    o.append(V, '''

@login_required
@require_POST
def item_describe(request, pk):
    item = get_object_or_404(Item, pk=pk, owner=request.user)
    if not item.photo:
        messages.error(request, "Add a photo first.")
        return redirect("item_update", pk=item.pk)
    details, source = describe_photo(item)
    # The form is filled with the suggestion. Nothing is saved until the user presses Save.
    form = ItemForm(instance=item, initial=details)
    context = {"form": form, "item": item, "source": source}
    return render(request, "lostfound/describe.html", context)
''')
    o.replace("lostfound/urls.py", '''name="item_photo"),
''', '''name="item_photo"),
    path("items/<int:pk>/describe/", views.item_describe, name="item_describe"),
''')
    o.write(T + "describe.html", '''
{% extends "lostfound/base.html" %}

{% block title %}Suggested details | Lost-and-Found{% endblock %}

{% block content %}
<h1 class="h3">Suggested details
  <span class="badge text-bg-light border fs-6">
    {% if source == "gemini" %}Written by Gemini AI{% else %}Demo mode{% endif %}
  </span>
</h1>
<p class="text-secondary">
  {% if source == "gemini" %}AI can make mistakes.{% else %}Only the colour was read from the photo.{% endif %}
  Check every field, correct it and save.
</p>
<div class="row g-4">
  <div class="col-md-4">{% include "lostfound/_photo.html" %}</div>
  <div class="col-md-8">
    <form method="post" enctype="multipart/form-data" class="card card-body"
          action="{% url 'item_update' item.pk %}">
      {% csrf_token %}
      {% include "lostfound/_fields.html" %}
      <button class="btn btn-brand" type="submit">Save these details</button>
    </form>
  </div>
</div>
{% endblock %}
''')
    o.replace(T + "item_detail.html", '''">Delete</a>
''', '''">Delete</a>
    {% if item.photo %}
    <form method="post" action="{% url 'item_describe' item.pk %}" class="mt-3">
      {% csrf_token %}
      <button class="btn btn-outline-primary btn-sm" type="submit">Suggest details from photo</button>
      <div class="form-text">With a Gemini key, this sends your photo to Google. Demo mode sends nothing.</div>
    </form>
    {% endif %}
''')

LESSON = lesson(
    title="Read the photo with Gemini AI",
    goal="Let Gemini look at the photo and suggest the details, with a demo mode for when there is no key or internet.",
    outcomes=["Send a photo to an AI API", "Ask for the answer as JSON", "Check the AI answer before using it"],
    analogy="Gemini is like a helper at the counter who looks at the item and fills the form in pencil. You still read the form, correct it and sign it.",
    concepts=AI_CONCEPTS,
    code=[("lostfound/services/ai.py", "def describe_photo", 11, "Try Gemini, then demo", ["The photo and the question travel together.", "No key, no internet or a strange answer all end in demo mode.", "Only the error type is logged, never the photo or the key."]),
          ("lostfound/services/ai.py", "def photo_part", 5, "The photo as text", ["JSON can hold only text, so the photo becomes base64 text.", "We send the small clean copy, not the original."]),
          ("lostfound/services/ai.py", "def check_details", 9, "Never trust the answer blindly", ["The category and colour must be in our own lists.", "Anything unexpected becomes a `ValueError`, and demo mode takes over."])],
    open="http://127.0.0.1:8000/items/",
    build=ai_build(P, "Add the `item_describe` view and `describe.html`."),
    expected=["Without a key: the colour is read by Pillow and a Demo mode badge is shown", "With a key: category, colour and description come with a Written by Gemini AI badge", "Nothing changes until you press Save these details"],
    mistakes=AI_MISTAKES,
    task=["Create a .env file and read it in settings.", "Send the photo and a question to Gemini.", "Write a demo mode that finds the main colour.", "Show the suggestion in a form that the user can correct."],
    done=["The page works without a key", ".env is listed in .gitignore", "The page always says where the suggestion came from"],
    extra="Also ask Gemini for a short title and add it to the schema.",
    quiz=[("Why is the key in .env?", "To keep it out of the code and GitHub."),
          ("Why do we check the AI answer?", "It can be wrong or in another format, and our form knows only some values."),
          ("What does demo mode really read from the photo?", "Only the main colour in the middle. It does not know what the item is.")])
