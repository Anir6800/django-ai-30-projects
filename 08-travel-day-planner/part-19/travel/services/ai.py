"""Travel tips from Gemini, with a demo mode that needs no key."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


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
        f"You are a friendly local guide in {city}, India.\n"
        "Here is a one-day plan:\n" + "\n".join(lines) + "\n"
        "Give 4 short, practical tips in simple English, under 120 words. "
        "Do not invent prices or timings. Use plain text without Markdown."
    )


def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={"model": settings.GEMINI_MODEL, "input": prompt, "store": False},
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
    return "\n".join(tips)
