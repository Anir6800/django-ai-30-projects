"""Gets saving tips from Gemini, with a demo mode that needs no key."""
import logging

import requests
from django.conf import settings

from .tips import rule_tips

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def saving_tips(data):
    """Returns (tips, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(data)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return rule_tips(data), "demo"


def build_prompt(data):
    """Only totals are sent. Notes such as "Medicine" never leave our server."""
    lines = [
        f"{row['name']}: {row['total']:.0f} rupees, last month {row['previous']:.0f}, "
        f"budget {row['budget'] or 'not set'}"
        for row in data["categories"]
    ]
    return (
        "You help a college student in India to save money. "
        "Write 3 short and kind tips in simple English. "
        "Write one tip on each line and start it with '- '. "
        "Use only the numbers below. Do not give advice about loans or investments. "
        "Do not use Markdown.\n" + "\n".join(lines)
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
