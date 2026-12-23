"""Fixes common English mistakes with clear rules. Every change is written down."""
import re

COMMON_MISTAKES = {
    "alot": "a lot", "adress": "address", "begining": "beginning", "cant": "can't",
    "could of": "could have", "definately": "definitely", "didnt": "didn't",
    "discuss about": "discuss", "doesnt": "doesn't", "dont": "don't", "grammer": "grammar",
    "im": "I'm", "ive": "I've", "isnt": "isn't", "more better": "better", "occured": "occurred",
    "pls": "please", "plz": "please", "recieve": "receive", "recieved": "received",
    "return back": "return", "seperate": "separate", "should of": "should have", "teh": "the",
    "thier": "their", "tommorow": "tomorrow", "untill": "until", "wont": "won't",
    "would of": "would have", "writting": "writing",
}
DAYS = "monday|tuesday|wednesday|thursday|friday|saturday|sunday"


def fix_grammar(text):
    """Returns (fixed text, list of changes)."""
    changes = []
    text = text.replace("\u2019", "'")
    text = replace(text, r"[ \t]{2,}", " ", "Extra space", changes)
    text = replace(text, r"[ \t]+([,.!?;:])", r"\1", "Space before a mark", changes)
    text = replace(text, r"([,;])(?=[A-Za-z])", r"\1 ", "Space after a comma", changes)
    text = replace(text, r"\b(?!had\b|that\b)(\w+) \1\b", r"\1", "Double word", changes)
    text = replace_words(text, COMMON_MISTAKES, "Common mistake", changes)
    text = replace(text, r"\bi\b(?!\.\w)", "I", "Capital I", changes, flags=0)
    text = replace(text, rf"\b({DAYS})\b", capital_first, "Capital for a day", changes, flags=0)
    text = replace(text, r"(^|(?<!e\.g)(?<!i\.e)[.!?]\s+|\n\s*)([a-z])",
                   lambda m: m[1] + m[2].upper(), "Capital at the start", changes, flags=0)
    if "\n" not in text:  # a letter with many lines often ends with a name
        text = replace(text, r"(\w)\s*$", r"\1.", "Full stop at the end", changes)
    return text, changes


def capital_first(match):
    return match[0][0].upper() + match[0][1:]


def replace(text, pattern, new, name, changes, flags=re.IGNORECASE):
    """Works like re.sub, but also remembers every change."""
    def change(match):
        after = new(match) if callable(new) else match.expand(new)
        changes.append({"name": name, "before": match[0], "after": after})
        return after

    return re.sub(pattern, change, text, flags=flags)


def replace_words(text, words, name, changes):
    """Replaces whole words or phrases and keeps a capital first letter."""
    longest_first = sorted(words, key=len, reverse=True)
    pattern = r"\b(" + "|".join(map(re.escape, longest_first)) + r")\b(?!')"

    def pick(match):
        after = words[match[0].lower()]
        return after[0].upper() + after[1:] if match[0][0].isupper() else after

    return replace(text, pattern, pick, name, changes)
