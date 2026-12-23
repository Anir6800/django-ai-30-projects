"""Builds one week with rest days. Simple rules, no AI, and the same answer every time."""
from collections import Counter

from fitness.models import Exercise

# Which days of the week have a workout. The others are rest days.
WORKOUT_DAYS = {
    2: [0, 3], 3: [0, 2, 4], 4: [0, 1, 3, 5], 5: [0, 1, 2, 4, 5], 6: [0, 1, 2, 3, 4, 5],
}
# Each goal changes the main areas from workout to workout, so one area can rest.
FOCUS = {
    "general": [("legs", "core"), ("upper", "cardio"), ("stretch", "cardio")],
    "strength": [("legs", "core"), ("upper", "stretch"), ("legs", "cardio"), ("upper", "core")],
    "stamina": [("cardio", "legs"), ("cardio", "core"), ("cardio", "stretch")],
    "flexibility": [("stretch", "core"), ("stretch", "legs"), ("stretch", "upper")],
}
WARM_UP = {"name": "Warm-up", "minutes": 3,
           "how_to": "Walk slowly on the spot and make easy circles with your arms."}
COOL_DOWN = {"name": "Cool-down", "minutes": 2,
             "how_to": "Walk slower and slower, then breathe calmly."}


def fits(exercise, profile):
    """True when level, equipment and limits all match."""
    return (
        exercise.level <= profile.level
        and exercise.equipment in ["none", *profile.equipment]
        and not set(exercise.avoid_for) & set(profile.limits)
        and (exercise.low_impact or not profile.low_impact)
    )


def fill_day(pool, focus, minutes, used):
    """Adds exercises until the time is full. Nothing appears twice on one day."""
    chosen, areas = [], Counter()
    left = minutes - WARM_UP["minutes"] - COOL_DOWN["minutes"]
    while True:
        options = [e for e in pool if e not in chosen and e.minutes <= left]
        if not options:
            return chosen
        best = min(options, key=lambda e: (
            e.muscle not in focus, areas[e.muscle], used[e.name], e.name))
        chosen.append(best)
        areas[best.muscle] += 1
        used[best.name] += 1
        left -= best.minutes


def as_step(exercise):
    return {"name": exercise.name, "minutes": exercise.minutes, "how_to": exercise.how_to,
            "muscle": exercise.muscle}


def build_week(profile, exercises):
    """Returns 7 days. Each day has a number, a title, the minutes and the steps."""
    pool = [exercise for exercise in exercises if fits(exercise, profile)]
    names, used, week = dict(Exercise.MUSCLES), Counter(), []
    for number in range(7):
        if number not in WORKOUT_DAYS[profile.days] or not pool:
            week.append({"number": number, "title": "Rest day", "minutes": 0, "steps": []})
            continue
        turn = WORKOUT_DAYS[profile.days].index(number)
        focus = FOCUS[profile.goal][turn % len(FOCUS[profile.goal])]
        chosen = fill_day(pool, focus, profile.minutes, used)
        steps = [WARM_UP, *(as_step(exercise) for exercise in chosen), COOL_DOWN]
        week.append({
            "number": number,
            "title": " + ".join(names[area] for area in focus),
            "minutes": sum(step["minutes"] for step in steps),
            "steps": steps,
        })
    return week
