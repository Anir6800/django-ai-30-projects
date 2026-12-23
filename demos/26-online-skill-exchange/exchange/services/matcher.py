"""Finds students who can swap skills in both directions. No AI needed."""


def two_way(give, get):
    """Harmonic mean: high only when both sides are high, and 0 when one side is 0."""
    if give + get == 0:
        return 0
    return 2 * give * get / (give + get)


def share(part, whole):
    return len(part) / len(whole) if whole else 0


def names(skills):
    return {skill.name for skill in skills.all()}


def score_person(me, person):
    i_teach = names(me.teaches) & names(person.learns)
    they_teach = names(person.teaches) & names(me.learns)
    give = share(i_teach, names(person.learns))
    get = share(they_teach, names(me.learns))
    times = set(me.free_times) & set(person.free_times)
    score = 80 * two_way(give, get) + 20 * share(times, me.free_times)
    return {
        "person": person,
        "score": round(score),
        "i_teach": sorted(i_teach),
        "they_teach": sorted(they_teach),
        "times": [label for key, label in person.TIMES if key in times],
        "both_ways": bool(i_teach and they_teach),
    }


def find_matches(me, people):
    """Two-way matches first. People with nothing to swap are left out."""
    matches = [score_person(me, person) for person in people]
    useful = [m for m in matches if m["i_teach"] or m["they_teach"]]
    return sorted(useful, key=lambda m: (not m["both_ways"], -m["score"]))
