"""Writes a polite request message with Gemini, with a demo mode that needs no key."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def get_message(need):
    """Returns (message, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(need)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_message(need), "demo"


def build_prompt(need):
    # We never send names, phone numbers or details about donors.
    return (
        "Write a short, polite message in simple English. It asks a donor for blood.\n"
        f"Blood group of the patient: {need.blood_group}\n"
        f"Units: {need.units}\n"
        f"Needed by: {need.needed_by:%d %B %Y}\n"
        "Under 70 words. No pressure, no payment and no medical advice. "
        "Say that it is fine to say no, and that the blood bank will check the donor. "
        "Use plain text without Markdown."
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


def demo_message(need):
    """A ready-made letter with the facts filled in. No AI is used."""
    bags = "1 unit" if need.units == 1 else f"{need.units} units"
    return (
        f"Hello, a patient with blood group {need.blood_group} needs {bags} of blood "
        f"by {need.needed_by:%d %B %Y}. Would you be able to help? "
        "It is completely fine to say no. The blood bank will do its own check first. Thank you."
    )
