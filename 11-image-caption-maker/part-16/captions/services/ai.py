"""Captions and hashtags from Gemini, with a demo mode that needs no key."""
import base64
import json
import logging
import re

import requests
from django.conf import settings

from .caption_maker import make_captions, make_hashtags

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
SCHEMA = {
    "type": "object",
    "properties": {
        "captions": {"type": "array", "items": {"type": "string"}},
        "hashtags": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["captions", "hashtags"],
}


def suggest(post, facts):
    """Returns (captions, hashtags, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            question = {"type": "text", "text": build_prompt(post)}
            answer = ask_gemini([question, photo_part(post.photo)], SCHEMA)
            return *check_answer(json.loads(answer)), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    captions = make_captions(post.title, post.mood, facts)
    return captions, make_hashtags(post.topic, post.mood, facts), "demo"


def build_prompt(post):
    return (
        f"Write 3 different captions for this photo. Title: {post.title}. "
        f"Topic: {post.topic.name}. Mood: {post.get_mood_display()}. "
        "Use simple English and at most 20 words for each caption. "
        "Also give 8 short hashtags. Describe only what you can see. "
        "Do not guess the name, age, religion or caste of any person."
    )


def check_answer(data):
    """AI answers can have another shape, so we check them first."""
    if not isinstance(data, dict):
        raise ValueError("Unexpected answer")
    lists = [data.get("captions"), data.get("hashtags")]
    if not all(isinstance(x, list) and all(isinstance(y, str) for y in x) for x in lists):
        raise ValueError("Unexpected answer")
    captions = [text.strip()[:300] for text in lists[0] if text.strip()][:3]
    words = [re.sub(r"\W", "", tag.lower()) for tag in lists[1]]
    hashtags = [f"#{word[:28]}" for word in dict.fromkeys(words) if word][:10]
    if len(captions) < 3 or not hashtags:
        raise ValueError("The answer is too short")
    return captions, hashtags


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
