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
        f"Possible problem: {data['possible_problem']}\n"
        f"Reason: {data['reason']}\n"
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
