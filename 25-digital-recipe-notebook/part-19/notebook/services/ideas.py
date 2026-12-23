"""One more meal idea for the week, from Gemini or from the user's own notebook."""
import logging

import requests
from django.conf import settings

from .shopping import word_key

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def get_idea(names, recipes):
    """Returns (idea text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_gemini(build_prompt(names)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_idea(names, recipes), "demo"


def build_prompt(names):
    # Only food names are sent. Dates, people and recipes stay on our server.
    return (
        "You help an Indian family plan simple home meals.\n"
        f"They already buy: {', '.join(names)}\n"
        "Suggest one more dish that uses mostly these foods. "
        "Give the name, the extra foods to buy and 4 short steps. "
        "Use simple English, under 120 words, plain text without Markdown."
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


def demo_idea(names, recipes):
    """Finds the recipe in the notebook that shares the most food with the list."""
    have = {word_key(name) for name in names}
    best, best_share, best_foods = None, 0, []
    for recipe in recipes:
        foods = [item.name for item in recipe.ingredients.all()]
        shared = [name for name in foods if word_key(name) in have]
        if foods and len(shared) / len(foods) > best_share:
            best, best_share, best_foods = recipe, len(shared) / len(foods), foods
    if not best:
        return "No other recipe in your notebook uses these foods. Add more recipes."
    extra = [name for name in best_foods if word_key(name) not in have]
    return (
        f"Try {best.title} from your notebook. You already buy {len(best_foods) - len(extra)} "
        f"of its {len(best_foods)} ingredients.\n"
        f"Also buy: {', '.join(extra) or 'nothing'}."
    )
