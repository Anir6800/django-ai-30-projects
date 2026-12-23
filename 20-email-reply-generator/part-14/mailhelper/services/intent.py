"""Guesses what kind of email it is by looking for keywords."""
import re

KEYWORDS = {
    "complaint": ["complaint", "problem", "broken", "unhappy", "not working", "delay", "damaged",
                  "refund", "disappointed", "wrong"],
    "meeting": ["meeting", "meet", "schedule", "appointment", "invitation", "invite", "join us"],
    "leave": ["leave", "absent", "fever", "sick", "holiday"],
    "question": ["question", "doubt", "which", "how", "what", "when", "where", "explain", "could you tell"],
    "thanks": ["thank you", "thanks", "grateful", "appreciate"],
}
SUBJECT_POINTS = 3  # a word in the subject is more important than a word in the text


def find_words(text, words):
    return [word for word in words if re.search(rf"\b{re.escape(word)}\b", text, re.IGNORECASE)]


def detect_intent(subject, body):
    """Returns the best intent and the words that were found for it."""
    best, best_score, best_words = "other", 0, []
    for intent, words in KEYWORDS.items():
        in_subject, in_body = find_words(subject, words), find_words(body, words)
        score = SUBJECT_POINTS * len(in_subject) + len(in_body)
        if score > best_score:
            found = list(dict.fromkeys(in_subject + in_body))  # removes duplicates
            best, best_score, best_words = intent, score, found
    return {"intent": best, "words": best_words}
