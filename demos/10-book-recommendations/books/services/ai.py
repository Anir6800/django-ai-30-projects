"""A friendly note about the best suggestion, from Gemini or from our own reasons."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def get_note(items, liked_titles):
    """Returns (note, source). Source is "gemini" or "demo"."""
    if not items:
        return "", "demo"
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(items[0], liked_titles)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_note(items[0]), "demo"


def build_prompt(item, liked_titles):
    # We send book titles and moods only. The user's name stays on our server.
    return (
        "You are a friendly librarian for college students in India.\n"
        f"Suggested book: {item['title']} by {item['author']} ({item['genre']})\n"
        f"Why our program chose it: {'; '.join(item['reasons'])}\n"
        f"Books the reader liked: {', '.join(liked_titles) or 'none yet'}\n"
        "Say in 3 short sentences why this reader may like the book. "
        "Do not tell the ending. Use simple English and plain text without Markdown."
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


def demo_note(item):
    """Puts the reasons of our own program into a short text."""
    lines = [f"{item['title']} is your best match with {item['score']}%."]
    lines += [f"{reason}." for reason in item["reasons"]]
    return "\n".join(lines)
