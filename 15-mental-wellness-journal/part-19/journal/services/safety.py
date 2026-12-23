"""Finds words that may mean a person is in danger. Then the page shows help contacts.

A word list is simple and will miss things. That is why the help numbers are on every page.
This check never diagnoses anything, and the text is never sent to an AI.
"""
import re

CRISIS_PHRASES = [
    "suicide", "suicidal", "kill myself", "killing myself", "end my life", "ending my life",
    "take my own life", "want to die", "wanna die", "wish i was dead", "wish i were dead",
    "better off dead", "better off without me", "do not want to live", "dont want to live",
    "do not want to be alive", "dont want to be alive", "no reason to live", "end it all",
    "hurt myself", "hurting myself", "harm myself", "harming myself", "self harm",
    "cut myself", "cutting myself", "marna chahta", "marna chahti", "mar jana chahta",
    "mar jana chahti", "jeena nahi chahta", "jeena nahi chahti", "khudkushi", "aatmahatya",
]


def clean(text):
    """Small letters, no apostrophes, and single spaces between words."""
    text = text.lower().replace("'", "").replace("\u2019", "")
    return " ".join(re.findall(r"\w+", text))


def needs_help(text):
    words = f" {clean(text)} "
    return any(f" {phrase} " in words for phrase in CRISIS_PHRASES)
