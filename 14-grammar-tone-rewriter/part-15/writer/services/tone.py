"""Changes the tone of a text with word lists."""
import re

from .grammar import replace_words

TONE_WORDS = {
    "formal": {
        "hi": "hello", "hey": "hello", "thanks": "thank you", "wanna": "want to", "gonna": "going to",
        "can't": "cannot", "don't": "do not", "won't": "will not", "didn't": "did not",
        "doesn't": "does not", "isn't": "is not", "i'm": "I am", "i've": "I have", "guys": "everyone",
        "asap": "as soon as possible", "kids": "children", "mam": "Madam", "sir": "Sir",
    },
    "friendly": {
        "dear sir or madam": "hi", "cannot": "can't", "do not": "don't", "will not": "won't",
        "did not": "didn't", "does not": "doesn't", "kindly": "please", "require": "need",
        "assistance": "help", "regarding": "about", "attend": "come to",
        "at your earliest convenience": "when you have time", "yours faithfully": "best wishes",
    },
    "simple": {
        "in order to": "to", "utilize": "use", "utilized": "used", "commence": "start",
        "commenced": "started", "approximately": "about", "prior to": "before",
        "numerous": "many", "purchase": "buy", "purchased": "bought", "terminate": "end",
        "demonstrate": "show", "demonstrates": "shows", "due to the fact that": "because",
        "assistance": "help", "subsequently": "later", "in the event that": "if",
    },
}


def change_tone(text, tone):
    """Returns (new text, list of changes)."""
    changes = []
    text = replace_words(text, TONE_WORDS[tone], f"{tone.title()} word", changes)
    # A new word at the start of a sentence may need a capital letter again.
    text = re.sub(r"(?:^|[.!?]\s+)[a-z]", lambda m: m[0][:-1] + m[0][-1].upper(), text)
    return text, changes
