"""Writes a reply from an email template and the user's own points."""
import re

GREETINGS = {"formal": "Dear {name},", "friendly": "Hi {name},", "sorry": "Dear {name},"}
CLOSINGS = {"formal": "Yours sincerely,", "friendly": "Best wishes,", "sorry": "Yours sincerely,"}
SORRY_LINE = "I am sorry for the trouble."
BASIC_BODY = "Thank you for your email.\n\n{points}"


def choose_template(templates, intent):
    """The user's own template first, then a sample, then a general one."""
    for wanted in (intent, "other"):
        found = [template for template in templates if template.intent == wanted]
        if found:
            return max(found, key=lambda template: (template.owner_id is not None, template.pk))
    return None


def fill(text, values):
    """Replaces {name}, {topic} and {points} in one pass. Other {words} stay."""
    return re.sub(r"\{(\w+)\}", lambda match: values.get(match[1], match[0]), text)


def write_points(key_points):
    lines = [line[0].upper() + line[1:] for line in key_points.splitlines() if line]
    lines = [line if line[-1] in ".!?" else line + "." for line in lines]
    return lines[0] if len(lines) == 1 else "\n".join("- " + line for line in lines)


def template_reply(email, body, my_name):
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", body)]
    if email.length == "short":  # keep the first paragraph and the answer
        paragraphs = [p for i, p in enumerate(paragraphs) if i == 0 or "{points}" in p]
    if email.tone == "sorry":
        paragraphs.insert(1, SORRY_LINE)
    topic = re.sub(r"^((re|fwd?):\s*)+", "", email.subject, flags=re.IGNORECASE)
    values = {"name": email.sender_name, "topic": topic, "points": write_points(email.key_points)}
    ending = f"{CLOSINGS[email.tone]}\n{my_name}"
    text = fill("\n\n".join([GREETINGS[email.tone], *paragraphs]), values) + "\n\n" + ending
    return f"Re: {topic}", text
