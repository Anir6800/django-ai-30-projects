"""The day plan from Gemini, with a demo mode that needs no key."""
import json
import logging

import requests
from django.conf import settings

from .planner import follow_order, plan_trip

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
# The exact shape of the answer that we want.
STOP = {"type": "object", "required": ["place", "why"],
        "properties": {"place": {"type": "integer"}, "why": {"type": "string"}}}
SCHEMA = {"type": "object", "required": ["stops", "tips"], "properties": {
    "stops": {"type": "array", "items": STOP},
    "tips": {"type": "array", "items": {"type": "string"}},
}}


def make_plan(trip):
    """Returns (plan, source). Gemini chooses the places, and our planner checks every stop."""
    if settings.GEMINI_API_KEY:
        try:
            return ask_for_plan(trip), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    plan = plan_trip(trip)
    return {**plan, "tips": demo_tips(trip.city, plan["stops"])}, "demo"


def ask_for_plan(trip):
    places = list(trip.places())
    if not places:
        raise ValueError("There is no place to choose from")
    answer = json.loads(ask_gemini(build_prompt(trip, places)))
    order, tips = read_plan(answer, places)
    plan = follow_order(trip, order)
    if not plan["stops"]:
        raise ValueError("No stop of this plan is possible")
    chosen = {place.pk for place in order}
    plan["skipped"] += [{"name": place.name, "reason": "Gemini did not choose it"}
                        for place in places if place.pk not in chosen]
    return {**plan, "tips": tips}


def build_prompt(trip, places):
    # We never send the user's name, the date or the start point.
    lines = [
        f"Number {place.pk}: {place.name}, {place.get_interest_display()}, ticket Rs {place.ticket}, "
        f"open {place.opens:%H:%M} to {place.closes:%H:%M}, visit {place.visit_minutes} minutes, "
        f"position {place.lat}, {place.lng}"
        for place in places
    ]
    return (
        f"You are a local guide in {trip.city}, India. Plan one good day.\n"
        f"Time: {trip.start_time:%H:%M} to {trip.end_time:%H:%M}. "
        f"Budget for tickets and travel: Rs {trip.budget}.\n"
        "Use only these places:\n" + "\n".join(lines) + "\n"
        "Choose places and put them in a good order. Think about opening hours, short travel, "
        "a mix of interests, and evening places at the end. For each stop, write one short "
        "reason in simple English. Then write 4 short tips. Do not invent places or prices."
    )


def read_plan(answer, places):
    """Never trust an AI answer: unknown and repeated places are left out."""
    left = {place.pk: place for place in places}
    order = []
    try:
        for stop in answer["stops"]:
            place = left.pop(stop["place"], None)
            if place:
                place.why = str(stop["why"])[:200]
                order.append(place)
        tips = [str(tip)[:300] for tip in answer["tips"]][:4]
    except (KeyError, TypeError) as error:
        raise ValueError("The answer has a wrong shape") from error
    return order, "\n".join(tips)


def ask_gemini(prompt):
    response = requests.post(
        API_URL,
        headers={"x-goog-api-key": settings.GEMINI_API_KEY},
        json={"model": settings.GEMINI_MODEL, "input": prompt, "store": False,
              "response_format": {
                  "type": "text", "mime_type": "application/json", "schema": SCHEMA}},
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


TIPS = {
    "Religious places": "Wear clothes that cover your shoulders and knees, and be ready to remove your shoes.",
    "Nature and views": "Carry water and a cap. Early morning or evening light is best for photos.",
    "Food": "Choose busy stalls where food is cooked fresh in front of you.",
    "Shopping": "Ask the price at two or three shops before you buy.",
    "History": "Take a local guide or read the boards. The story makes the place interesting.",
    "Art and museums": "Ask at the ticket counter about student discounts and photo rules.",
}


def demo_tips(city, stops):
    """Ready-made tips for the kinds of places in the plan. No AI is used."""
    if not stops:
        return "Your plan has no stops yet. Try more time, more money or more interests."
    tips = [f"Start on time, because {stops[0]['name']} is your first stop in {city}."]
    kinds = dict.fromkeys(stop["interest"] for stop in stops)  # keeps the order, removes repeats
    tips += [TIPS[kind] for kind in kinds]
    return "\n".join(tips)
