"""Finds good teammates with simple set maths. No AI needed."""
WEIGHTS = {"skills": 60, "interests": 20, "days": 20}  # together 100


def jaccard(first, second):
    """Shared items divided by all different items: 0 is nothing shared, 1 is the same."""
    first, second = set(first), set(second)
    if not first | second:
        return 0
    return len(first & second) / len(first | second)


def score_person(person, owner, missing):
    """Compares one profile with the idea's owner and the skills that are still missing."""
    skills = {skill.name for skill in person.skills.all()}
    covers = skills & missing
    score = (
        WEIGHTS["skills"] * (len(covers) / len(missing) if missing else 0)
        + WEIGHTS["interests"] * jaccard(person.interests, owner.interests)
        + WEIGHTS["days"] * jaccard(person.free_days, owner.free_days)
    )
    return {
        "person": person,
        "score": round(score),
        "covers": sorted(covers),
        "shared_interests": [n for n in person.interest_names() if n in owner.interest_names()],
        "shared_days": [n for n in person.day_names() if n in owner.day_names()],
    }


def rank_people(people, owner, missing):
    """Best match first. People who cover no missing skill are left out."""
    matches = [score_person(person, owner, set(missing)) for person in people]
    useful = [match for match in matches if match["covers"]]
    return sorted(useful, key=lambda m: (-m["score"], m["person"].name))


def suggest_team(matches, missing, size=3):
    """Picks again and again the person who covers most of what is still missing."""
    left, team = set(missing), []

    def gain(match):
        return len(left & set(match["covers"])), match["score"]

    while left and len(team) < size:
        best = max(matches, key=gain, default=None)
        if best is None or gain(best)[0] == 0:
            break
        team.append(best)
        left -= set(best["covers"])
    return team, sorted(left)
