# Part 13: Main logic: build a week

**Project:** AI Fitness Workout Generator | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Write Python rules that build a weekly plan with rest days and leave out exercises that do not fit.

After this part you can:

- Filter a list with several rules
- Fill a time limit step by step
- Spread work and rest over a week

## The idea in simple words

Think of packing a school bag. First you take out what you may not carry. Then you add one useful thing at a time until the bag is full.

- **Set:** A group without doubles. `&` finds what two sets share.
- **Greedy algorithm:** Take the best choice now, then repeat with what is left.
- **Rest day:** A day without a workout, so muscles can recover.

## Run this part

This folder is a complete project. Open a terminal **inside this folder** and run:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Or on Mac/Linux:

```bash
source venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/planner/ in your browser.

## Build it yourself, step by step

1. Create the folder `fitness/services/` with an empty `__init__.py`.
2. Write `fits` and test it in the shell.
3. Write `fill_day` and `build_week`.
4. Create the planner view and page.
5. Change your sore areas and compare the plans.

## Files in this part

| File | Status |
|---|---|
| `fitness/services/__init__.py` | new |
| `fitness/services/planner.py` | new |
| `fitness/static/fitness/style.css` | changed |
| `fitness/templates/fitness/_day.html` | new |
| `fitness/templates/fitness/base.html` | changed |
| `fitness/templates/fitness/planner.html` | new |
| `fitness/urls.py` | changed |
| `fitness/views.py` | changed |

## Code explained

### Safety first

`fitness/services/planner.py`

```python
def fits(exercise, profile):
    """True when level, equipment and limits all match."""
    return (
        exercise.level <= profile.level
        and exercise.equipment in ["none", *profile.equipment]
        and not set(exercise.avoid_for) & set(profile.limits)
        and (exercise.low_impact or not profile.low_impact)
    )
```

- All four rules must be true.
- One shared sore area is enough to leave an exercise out.

### Fill the time

`fitness/services/planner.py`

```python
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
```

- `options` has only exercises that still fit.
- `min` prefers the main areas and exercises used less often.

### Rest days

`fitness/services/planner.py`

```python
WORKOUT_DAYS = {
    2: [0, 3], 3: [0, 2, 4], 4: [0, 1, 3, 5], 5: [0, 1, 2, 4, 5], 6: [0, 1, 2, 3, 4, 5],
}
```

- Every row leaves at least one day free.
- 3 days means: workout, rest, workout, rest, workout, rest, rest.

## Expected output

- A week with 7 cards and clear rest days
- Each workout starts with a warm-up and ends with a cool-down
- With a sore knee, knee exercises are missing

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The page never finishes loading | The loop must end when no exercise fits the time left. |
| `KeyError: 7` | The form must allow only 2 to 6 days. |
| The same exercise comes every day | Count in `used` how often each exercise was chosen. |

## Quick quiz

1. What does & do with two sets?

   <details><summary>Answer</summary>It finds the items that are in both sets.</details>

2. What happens when no exercise fits?

   <details><summary>Answer</summary>All days become rest days and the page explains why.</details>

3. Why do we change the main areas each day?

   <details><summary>Answer</summary>So one area can rest while another works.</details>

---

Next: [Part 14](../part-14/README.md)
