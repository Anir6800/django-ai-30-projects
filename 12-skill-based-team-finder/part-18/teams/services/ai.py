"""Writes a first invite message with Gemini, with a demo mode that needs no key."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def get_message(idea, match):
    """Returns (message, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(idea, match)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_message(idea, match), "demo"


def build_prompt(idea, match):
    # No names and no contact details are sent, only the idea and the shared points.
    return (
        "Write a short, friendly message from one college student to another in India.\n"
        f"Purpose: invite the student to join the project '{idea.title}'.\n"
        f"About the project: {idea.summary[:400]}\n"
        f"Skills we hope they bring: {', '.join(match['covers'])}\n"
        f"Same interests: {', '.join(match['shared_interests']) or 'none'}\n"
        "Use simple English, under 70 words, plain text. Do not invent names or facts."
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


def demo_message(idea, match):
    lines = [
        f"Hello! I am building a project called {idea.title}.",
        f"We still need someone who knows {', '.join(match['covers'])}, and your profile fits well.",
    ]
    if match["shared_interests"]:
        lines.append(f"We are both interested in {', '.join(match['shared_interests'])}.")
    if match["shared_days"]:
        lines.append(f"We are both free on {', '.join(match['shared_days'])}.")
    lines.append("Would you like to join a short meeting to talk about it?")
    return " ".join(lines)
