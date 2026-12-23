"""Short motivation and tips with Gemini, with a demo mode that needs no key."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

# Words that do not belong in this app. An answer with one of them is not shown.
NOT_ALLOWED = ["calorie", "weight loss", "lose weight", "losing weight", "burn fat", "belly fat",
               "diet", "skinny", "no pain", "push through"]


def get_tips(profile):
    """Returns (text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return check(ask_gemini(build_prompt(profile))), "gemini"
        except (requests.RequestException, ValueError) as error:
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_tips(profile), "demo"


def check(text):
    if any(word in text.lower() for word in NOT_ALLOWED):
        raise ValueError("Answer not suitable")
    return text


def build_prompt(profile):
    # Sore areas are health data. They are never sent.
    return (
        "Write one friendly sentence of motivation and three short tips for a weekly "
        "movement plan.\n"
        f"Goal: {profile.get_goal_display()}. Level: {profile.get_level_display()}. "
        f"{profile.days} days a week, {profile.minutes} minutes a day.\n"
        "Rules: simple English, under 90 words, plain text, each tip on its own line. "
        "Say that rest and skipping a day are fine. Do not write about weight, body "
        "shape, food or medicine. Give no medical advice and make no promises."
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


GOAL_TIPS = {
    "general": "Choose a fixed time, for example after your last class.",
    "strength": "Move slowly. A slow, clean movement is better than many fast ones.",
    "stamina": "Go at a speed where you can still talk in full sentences.",
    "flexibility": "Stretch only until you feel a light pull, never pain.",
}


def demo_tips(profile):
    """Ready sentences, chosen by goal."""
    return "\n".join([
        f"{profile.minutes} minutes is a good start, and every bit of movement counts.",
        f"- {GOAL_TIPS[profile.goal]}",
        "- Keep some water near you and wear shoes that do not slip.",
        "- Missed a day? Just continue with the next one. Rest is part of the plan.",
    ])
