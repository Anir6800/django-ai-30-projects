"""A short style tip for the best outfit, from Gemini or from our own rules."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def get_tip(outfits, weather, occasion):
    """Returns (tip, source). Source is "gemini" or "demo"."""
    if not outfits:
        return "", "demo"
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(outfits[0], weather, occasion)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_tip(outfits[0], weather), "demo"


def build_prompt(outfit, weather, occasion):
    # We send clothes and weather only. The user's name and city stay on our server.
    return (
        "You are a friendly style helper for students in India.\n"
        f"Weather: feels like {weather['feels']} degrees, rain {weather['rain']}%\n"
        f"Occasion: {occasion}\n"
        f"Outfit: {', '.join(item['name'] for item in outfit['items'])}\n"
        "Give one practical style tip in 2 short sentences. "
        "Do not comment on body shape. Use simple English and plain text, no Markdown."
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


def demo_tip(outfit, weather):
    first = f"Start with the {outfit['items'][0]['name']}."
    if weather["rain"] >= 50:
        return f"{first} Keep a dry pair of socks in your bag."
    if weather["feels"] >= 30:
        return f"{first} Carry a water bottle and stay in the shade."
    if weather["feels"] < 14:
        return f"{first} Take off one layer when you are indoors."
    return f"{first} Roll up the sleeves if it gets warm."
