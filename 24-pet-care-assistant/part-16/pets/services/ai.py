"""Writes care tips with Gemini, with a demo mode that needs no key."""
import logging

import requests
from django.conf import settings

from .tips import TIPS, TOPICS

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def care_tips(pet, topic):
    """Returns (list of tips, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return split_tips(ask_gemini(build_prompt(pet, topic))), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return TIPS[(pet.species, topic)], "demo"


def build_prompt(pet, topic):
    # We send only the kind, the breed and the age. No names and no notes.
    return (
        "Give 4 short, basic care tips in simple English.\n"
        f"Pet: {pet.get_species_display()}, age: {pet.age}\n"
        f"Breed: {pet.breed or 'not known'}\n"
        f"Topic: {dict(TOPICS)[topic]}\n"
        "Write one tip on each line, without numbers or Markdown. "
        "Do not name an illness, a medicine or a dose. "
        "If something can be dangerous, say that a vet must be asked."
    )


def split_tips(answer):
    """One tip for each line, without signs such as - or *."""
    return [line.strip(" -*") for line in answer.splitlines() if line.strip(" -*")]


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
