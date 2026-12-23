"""Writes a product description with Gemini, with a demo mode that needs no key."""
import base64
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def write_description(product):
    """Returns (text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            parts = [{"type": "text", "text": build_prompt(product)}]
            photo = product.photos.first()
            if photo:
                parts.append(photo_part(photo.photo))
            return ask_gemini(parts)[:1000], "gemini"
        except (requests.RequestException, ValueError, OSError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_description(product), "demo"


def product_facts(product):
    """Only facts for the public page. The contact and the seller name are not here."""
    age = f"{product.age_years} years" if product.age_years else "less than 1 year"
    return {
        "Item": product.title,
        "Category": product.category.name,
        "Condition": product.get_condition_display(),
        "Age": age,
        "Price when new": f"Rs {product.original_price}",
        "Pick up in": product.area,
    }


def build_prompt(product):
    lines = [f"{name}: {value}" for name, value in product_facts(product).items()]
    return (
        "Write an honest description for a second-hand item in simple English. "
        "Use 3 to 5 short sentences and no Markdown. "
        "Use only these facts and what you see in the photo. "
        "Do not invent a brand, bill or warranty. Mention damage that you see.\n"
        + "\n".join(lines)
    )


def demo_description(product):
    """No AI here: ready sentences filled with the facts of the product."""
    conditions = {"new": "It looks nearly new.", "good": "It is in good condition.",
                  "used": "It was used a lot, so the price is low."}
    facts = product_facts(product)
    return (
        f"{product.title} for sale. {conditions[product.condition]} "
        f"Age: {facts['Age']}. The price when new was {facts['Price when new']}. "
        f"You can check it before you buy. Pick up in {product.area}."
    )


def photo_part(photo):
    """The photo as text (base64), because JSON cannot carry a file."""
    with photo.open("rb") as file:
        data = base64.b64encode(file.read()).decode()
    return {"type": "image", "data": data, "mime_type": "image/jpeg"}


def ask_gemini(parts, schema=None):
    body = {"model": settings.GEMINI_MODEL, "input": parts, "store": False}
    if schema:  # ask for JSON, so Python can read the answer
        body["response_format"] = {
            "type": "text", "mime_type": "application/json", "schema": schema,
        }
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json=body,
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
