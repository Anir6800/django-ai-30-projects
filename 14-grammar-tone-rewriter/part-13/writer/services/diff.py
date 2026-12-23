"""Compares two texts word by word, so the page can colour the changes."""
import re
from difflib import SequenceMatcher


def compare_words(before, after):
    """Returns pieces such as {"kind": "same", "text": "..."}; other kinds are "old" and "new"."""
    a = re.findall(r"\S+\s*", before)
    b = re.findall(r"\S+\s*", after)
    pieces = []
    for action, a1, a2, b1, b2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if action == "equal":
            pieces.append({"kind": "same", "text": "".join(b[b1:b2])})
            continue
        if a1 < a2:
            pieces.append({"kind": "old", "text": "".join(a[a1:a2])})
        if b1 < b2:
            pieces.append({"kind": "new", "text": "".join(b[b1:b2])})
    return pieces
