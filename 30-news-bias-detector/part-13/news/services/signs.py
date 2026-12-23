"""Finds words that can show feelings or one side. It does not check if a story is true."""
import re

# kind: (label, reason, words)
KINDS = {
    "emotional": ("Emotional", "Makes the reader feel something, not only know something.", [
        "amazing", "awful", "brilliant", "brutal", "chaos", "destroy", "destroyed", "destroys",
        "disaster", "disastrous", "furious", "greedy", "hate", "hates", "horrible", "incredible",
        "miracle", "outrageous", "perfect", "ruin", "ruined", "shameful", "shocking", "stunning",
        "terrible", "terrifying", "wonderful",
    ]),
    "absolute": ("Absolute", "Leaves no room for exceptions. Real life usually has some.", [
        "all their", "always", "completely", "every single", "everyone",
        "everything", "forever", "never", "no one", "nobody", "nothing", "totally",
    ]),
    "one-sided": ("One-sided", "Shows the writer's opinion or doubt as if it were a fact.", [
        "claims", "clearly", "of course", "obviously", "refuses to admit", "so-called",
        "without doubt", "must stop", "do not want you to know",
    ]),
    "unnamed": ("Unnamed source", "Does not say who said it, so it cannot be checked.", [
        "everyone knows", "experts say", "it is said", "many people say", "some people say",
        "sources say", "studies show", "people are saying",
    ]),
}
KIND_OF = {word: kind for kind, (_, _, words) in KINDS.items() for word in words}
# Longer phrases come first, so "everyone knows" is found before "everyone".
PATTERN = re.compile(
    r"\b(" + "|".join(re.escape(w) for w in sorted(KIND_OF, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)


def split_signs(text):
    """Cuts the text into pieces. A piece with a sign also has a kind."""
    pieces = []
    for part in PATTERN.split(text):
        if part:
            pieces.append({"text": part, "kind": KIND_OF.get(part.lower(), "")})
    return pieces


def find_signs(text):
    return [piece for piece in split_signs(text) if piece["kind"]]


def count_kinds(signs):
    return {kind: sum(sign["kind"] == kind for sign in signs) for kind in KINDS}


def signs_per_100_words(sign_count, text):
    words = len(text.split())
    return round(100 * sign_count / words, 1) if words else 0


def level(rate):
    if rate < 1:
        return "Few signs"
    return "Some signs" if rate < 4 else "Many signs"


def explain(pieces):
    """One row for each different word, for the table under the story."""
    rows = {}
    for piece in pieces:
        if piece["kind"]:
            word = piece["text"].lower()
            label, reason, _ = KINDS[piece["kind"]]
            row = rows.setdefault(word, {
                "word": word, "kind": piece["kind"], "label": label, "reason": reason, "count": 0,
            })
            row["count"] += 1
    return list(rows.values())
