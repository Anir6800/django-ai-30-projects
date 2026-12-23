"""Compares a leaf with every plant in the list and gives points. No AI needed."""

# Shape says the most about a plant. Colour says little, because light changes it.
POINTS = {"leaf_shape": 40, "leaf_edge": 20, "leaf_size": 20, "leaf_smell": 10, "leaf_colour": 10}
NAMES = {"leaf_shape": "shape", "leaf_edge": "edge", "leaf_size": "size",
         "leaf_smell": "smell", "leaf_colour": "colour"}


def compare(plant, answers):
    """Points for each answer that is the same as in our plant list."""
    same = [key for key in POINTS if answers[key] and answers[key] == getattr(plant, key)]
    return {
        "plant": plant,
        "score": sum(POINTS[key] for key in same),
        "reasons": ", ".join(NAMES[key] for key in same),
    }


def find_matches(answers, plants):
    """The three closest plants, best first."""
    results = [compare(plant, answers) for plant in plants]
    results.sort(key=lambda result: result["score"], reverse=True)
    return [result for result in results[:3] if result["score"] > 0]


def get_confidence(matches):
    """Good needs many points and a clear distance from the second plant."""
    best = matches[0]["score"] if matches else 0
    second = matches[1]["score"] if len(matches) > 1 else 0
    if best >= 80 and best - second >= 20:
        return "good"
    return "fair" if best >= 60 else "low"
