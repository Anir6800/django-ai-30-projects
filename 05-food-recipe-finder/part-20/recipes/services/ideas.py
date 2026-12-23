"""A new recipe idea from Gemini, with a demo mode that needs no key."""
import json
import logging
import re

import requests
from django.conf import settings

from .finder import LEVEL, find_food, split_names

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "minutes": {"type": "integer"},
        "ingredients": {"type": "array", "items": {"type": "string"}},
        "steps": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["title", "minutes", "ingredients", "steps"],
}


def get_idea(names, profile, index):
    """Returns (idea, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            idea = ask_gemini(build_prompt(names, profile))
            return check_idea(idea, profile, index), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_idea(names, profile, index), "demo"


def build_prompt(names, profile):
    return (
        "You are a careful home cook in India. Suggest one simple recipe.\n"
        f"Food at home: {', '.join(names)}\n"
        f"Diet: {profile.get_diet_display()}\n"
        f"Never use these allergens: {', '.join(profile.allergies) or 'none'}\n"
        "Use at most 8 ingredients and 6 short steps in simple English. "
        "Meat, fish and eggs must be fully cooked."
    )


def check_idea(idea, profile, index):
    """AI can make mistakes, so our own rules check the answer again."""
    if not isinstance(idea, dict) or not isinstance(idea.get("minutes"), int):
        raise ValueError("The answer has a wrong format")
    lists = [idea.get("ingredients"), idea.get("steps")]
    texts = [idea.get("title")] + [x for part in lists if isinstance(part, list) for x in part]
    if not all(lists) or not all(isinstance(x, str) and x.strip() for x in texts):
        raise ValueError("The answer has a wrong format")
    if unsafe_foods(" ".join(texts), profile, index):
        raise ValueError("The idea does not fit the diet or allergies")
    return {key: idea[key] for key in SCHEMA["required"]}


def is_allowed(food, profile):
    allergens = split_names(food.allergens)
    return LEVEL[food.diet] <= LEVEL[profile.diet] and not set(allergens) & set(profile.allergies)


def unsafe_foods(text, profile, index):
    """Known foods in the text that this user must not eat."""
    return [name for name, food in index.items() if not is_allowed(food, profile)
            and re.search(rf"(?<![a-z]){re.escape(name)}(s|es)?(?![a-z])", text.lower())]


def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={
            "model": settings.GEMINI_MODEL, "input": prompt, "store": False,
            "response_format": {
                "type": "text", "mime_type": "application/json", "schema": SCHEMA,
            },
        },
        timeout=30,
    )
    response.raise_for_status()
    return json.loads(read_answer(response.json()))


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


def demo_idea(names, profile, index):
    """Fills a fixed text pattern. It is not a tested recipe, and the page says so."""
    foods = [food for food in (find_food(name, index) for name in names) if food]
    foods = [food for food in {f.name: f for f in foods}.values() if is_allowed(food, profile)]
    main = [food.name for food in foods if food.category in ("vegetable", "protein")][:3]
    grain = next((food.name for food in foods if food.category == "grain"), "")
    if not main:
        return {"title": "Add a vegetable or protein to get an idea", "minutes": 0,
                "ingredients": [], "steps": []}
    together = " and ".join([", ".join(main[:-1]), main[-1]] if len(main) > 1 else main)
    steps = [
        f"Wash and cut the {together}.",
        "If you use dal or beans, boil them first until soft.",
        f"Cook the {together} in a little oil until everything is fully cooked.",
        "Add salt and spices that you can eat safely.",
    ]
    if grain:
        steps.append(f"Cook the {grain} separately and serve together.")
    return {"title": f"Simple {together} pan", "minutes": 25,
            "ingredients": main + ([grain] if grain else []) + ["oil", "salt"], "steps": steps}
