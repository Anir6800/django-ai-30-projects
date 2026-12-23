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
        f"Possible plant: {data['possible_plant']}\n"
        f"Reason: {data['reason']}\n"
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
    return "\n".join(lines)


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
