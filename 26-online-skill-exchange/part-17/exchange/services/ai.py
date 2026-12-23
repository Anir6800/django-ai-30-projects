"""Suggests a first message with Gemini, with a demo mode that needs no key."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def get_message(match):
    """Returns (message, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(match)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_message(match), "demo"


def build_prompt(match):
    # No names are sent, only the skills and the common free times.
    return (
        "Write a short, friendly first message between two college students in India.\n"
        "Purpose: ask for a free skill exchange. No money is involved.\n"
        f"They can teach me: {', '.join(match['they_teach']) or 'nothing yet'}\n"
        f"I can teach them: {', '.join(match['i_teach']) or 'nothing yet'}\n"
        f"We are both free on: {', '.join(match['times']) or 'not known'}\n"
        "Use simple English, under 60 words, plain text. Do not invent names or facts. "
        "Do not ask for a phone number or an address."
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


def demo_message(match):
    lines = ["Hello! I found your profile on Skill Exchange."]
    if match["they_teach"]:
        lines.append(f"I would love to learn {' and '.join(match['they_teach'])} from you.")
    if match["i_teach"]:
        lines.append(f"I can teach you {' and '.join(match['i_teach'])}.")
    if match["times"]:
        lines.append(f"We are both free on {match['times'][0].lower()}.")
    lines.append("Shall we try one session at the college library?")
    return " ".join(lines)
