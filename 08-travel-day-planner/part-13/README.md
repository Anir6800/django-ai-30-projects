# Part 13: Main logic: build the day plan

**Project:** AI Travel Day Planner | **Day 13 of 21** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Plan a good order of places in plain Python, within the time, budget and opening hours.

After this part you can:

- Calculate distance between two points
- Use a greedy algorithm
- Explain why a place was left out

## The idea in simple words

Think of eating at a food fair. You walk to the nearest free stall, eat, look around again, and stop when your money or time is over.

- **Greedy algorithm:** At every step, take the choice that looks best right now.
- **Haversine:** A formula for the distance between two points on a round Earth.
- **Constraint:** A limit we must not break: closing time, end time and money.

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

Open http://127.0.0.1:8000/trips/add/ in your browser.

## Build it yourself, step by step

1. Write `services/distance.py`.
2. Write `visit`, `problem` and `plan_day` in `services/planner.py`.
3. Call `plan_trip` when the button is pressed.
4. Create `_plan.html` with the list and the map.
5. Change the budget and see how the plan changes.

## Files in this part

| File | Status |
|---|---|
| `travel/services/distance.py` | new |
| `travel/services/maps.py` | changed |
| `travel/services/planner.py` | new |
| `travel/static/travel/style.css` | changed |
| `travel/templates/travel/_plan.html` | new |
| `travel/templates/travel/trip_detail.html` | changed |
| `travel/views.py` | changed |

## Code explained

### The greedy loop

`travel/services/planner.py`

```python
while True:
    options = [visit(place, here, now) for place in left]
    possible = [stop for stop in options if not problem(stop, money, end)]
    if not possible:
        break
    best = min(possible, key=lambda stop: (stop["enter"], stop["km"]))
    stops.append(best)
    left.remove(best["place"])
    here, now = (best["place"].lat, best["place"].lng), best["leave"]
    money -= best["cost"]
return summary(stops, options, money, budget, end)
```

- Try every place that is left.
- Keep only the possible ones.
- Choose the one we can enter first, then repeat.

### Check the three limits

`travel/services/planner.py`

```python
def problem(stop, money, end):
    """Returns the reason why a stop is not possible, or an empty text."""
    if stop["leave"] > to_minutes(stop["place"].closes):
        return "It closes before you can finish the visit"
    if stop["leave"] > end:
        return "Not enough time left"
    if stop["cost"] > money:
        return "Not enough money left"
    return ""
```

- Each limit has its own message.
- The page shows this reason to the user.

### Distance in km

`travel/services/distance.py`

```python
def distance_km(lat1, lng1, lat2, lng2):
    """The haversine formula: straight-line distance on a round Earth."""
    lat1, lng1, lat2, lng2 = map(radians, (lat1, lng1, lat2, lng2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))
```

- This is a straight line, not a road.
- The real road is usually longer.

## Expected output

- The plan shows each stop with start and end time
- The map joins the stops in order
- Places that do not fit are listed with a reason

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The loop never ends | Remove the chosen place from `left` in every round. |
| The plan is empty | Choose more interests or a longer day. |
| A stop starts before the place opens | Use `max(arrive, opens)` to wait at the gate. |

## Quick quiz

1. What is a greedy algorithm?

   <details><summary>Answer</summary>It takes the best-looking choice at each step.</details>

2. Does it always give the best possible day?

   <details><summary>Answer</summary>No. It is fast and good, but another order may fit one more place.</details>

3. Travel is 10 km at 20 km per hour. How many minutes?

   <details><summary>Answer</summary>30 minutes.</details>

---

Next: [Part 14](../part-14/README.md)
