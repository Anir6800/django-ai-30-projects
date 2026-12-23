"""Learning advice from Gemini, with a demo mode that needs no key."""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def get_advice(job_title, result):
    """Returns (advice text, source). Source is "gemini" or "demo"."""
    if settings.GEMINI_API_KEY:
        try:
            return check_plan(ask_gemini(build_prompt(job_title, result))), "gemini"
        except (requests.RequestException, ValueError) as error:
            # Log only the error type, so private data never reaches the logs.
            logger.warning("Gemini failed: %s", type(error).__name__)
    return demo_advice(job_title, result), "demo"


def check_plan(text):
    """The page shows one line per week, so we want the four weeks and nothing else."""
    weeks = [line.strip() for line in text.splitlines() if line.strip().startswith("Week ")]
    if len(weeks) != 4:
        raise ValueError("The plan does not have four weeks")
    return "\n".join(weeks)


def build_prompt(job_title, result):
    # Only skill names are sent. The resume itself stays on our server.
    return (
        "You are a friendly career mentor for college students in India.\n"
        f"Target job: {job_title}\n"
        f"Skills the student has: {', '.join(result['matched']) or 'none'}\n"
        f"Missing skills: {', '.join(result['missing']) or 'none'}\n"
        "Write a 4-week learning plan in simple English. Write exactly 4 lines. "
        "Start them with Week 1:, Week 2:, Week 3: and Week 4:. In each line "
        "name one skill, what to learn and one small thing to build. "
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


def demo_advice(job_title, result):
    missing = result["missing"]
    if not missing:
        return f"You already have the listed skills for {job_title}. Build one project to prove them."
    lines = [f"Your learning plan for {job_title}:"]
    for week, skill in enumerate(missing[:4], start=1):
        lines.append(f"Week {week}: Learn the basics of {skill} and make one small example.")
    if len(missing) > 4:
        lines.append("After that: " + ", ".join(missing[4:]) + ".")
    return "\n".join(lines)
