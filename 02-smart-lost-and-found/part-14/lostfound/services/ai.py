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


def photo_part(photo):
    """The photo as text (base64), because JSON cannot carry a file."""
    with photo.open("rb") as file:
        data = base64.b64encode(file.read()).decode()
    return {"type": "image", "data": data, "mime_type": "image/jpeg"}


def ask_gemini(parts, schema=None):
    body = {"model": settings.GEMINI_MODEL, "input": parts, "store": False}
    if schema:  # ask for JSON, so Python can read the answer
        body["response_format"] = {
            "type": "text", "mime_type": "application/json", "schema": schema,
        }
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json=body,
        timeout=30,
    )
    response.raise_for_status()
    return read_answer(response.json())


def read_answer(data):
    parts = [
        content.get("text", "")
        for step in data.get("steps", []) if step.get("type") == "model_output"
        for content in step.get("content", []) if content.get("type") == "text"
    ]
    text = "".join(parts).strip()
    if not text:
        raise ValueError("Gemini returned no text")
    return text
