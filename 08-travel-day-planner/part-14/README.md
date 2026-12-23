# Part 14: Gemini makes the day plan

**Project:** AI Travel Day Planner | **Day 14 of 21** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Let Gemini choose the places and their order, and check every stop with our own planner.

After this part you can:

- Send a clear prompt and get JSON back
- Check an AI answer before you use it
- Fall back to our own planner without a key

## The idea in simple words

Gemini is like a clever friend who suggests a day out. You still look at the clock, the ticket prices and your wallet before you say yes.

- **Structured output:** We send a schema, so the AI answers with JSON and not with a long text.
- **Validation:** Checking the answer. An AI can make mistakes with time and money.
- **Fallback:** Our planner from Part 13 makes the plan when there is no key or no internet.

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

1. Install `requests` and `python-dotenv`.
2. Copy `.env.example` to `.env`.
3. Optional: get a free key from https://aistudio.google.com/ and paste it after `GEMINI_API_KEY=`.
4. Load `.env` in settings.
5. Write `services/ai.py` with the prompt and the schema.
6. Add `follow_order` to `services/planner.py`.
7. Show the reasons and tips in `_plan.html`.
8. Privacy: on the free plan, Google may use what you send to improve its products. Never send real personal details.

## Files in this part

| File | Status |
|---|---|
| `.env.example` | new |
| `config/settings.py` | changed |
| `requirements.txt` | changed |
| `travel/services/ai.py` | new |
| `travel/services/planner.py` | changed |
| `travel/static/travel/style.css` | changed |
| `travel/static/travel/wait.js` | new |
| `travel/templates/travel/_plan.html` | changed |
| `travel/templates/travel/base.html` | changed |
| `travel/templates/travel/trip_detail.html` | changed |
| `travel/views.py` | changed |

## Code explained

### Ask, read, check

`travel/services/ai.py`

```python
def ask_for_plan(trip):
    places = list(trip.places())
    if not places:
        raise ValueError("There is no place to choose from")
    answer = json.loads(ask_gemini(build_prompt(trip, places)))
    order, tips = read_plan(answer, places)
    plan = follow_order(trip, order)
    if not plan["stops"]:
        raise ValueError("No stop of this plan is possible")
    chosen = {place.pk for place in order}
    plan["skipped"] += [{"name": place.name, "reason": "Gemini did not choose it"}
                        for place in places if place.pk not in chosen]
    return {**plan, "tips": tips}
```

- Gemini gives the order. `follow_order` does the real time and money sums.
- If no stop is possible, we use our own planner.

### Never trust the answer

`travel/services/ai.py`

```python
def read_plan(answer, places):
    """Never trust an AI answer: unknown and repeated places are left out."""
    left = {place.pk: place for place in places}
    order = []
    try:
        for stop in answer["stops"]:
            place = left.pop(stop["place"], None)
            if place:
                place.why = str(stop["why"])[:200]
                order.append(place)
        tips = [str(tip)[:300] for tip in answer["tips"]][:4]
    except (KeyError, TypeError) as error:
```

- `pop` allows each place only once.
- A place that is not in our list is ignored.

### Check every stop

`travel/services/planner.py`

```python
def follow_order(trip, places):
    """Walks through the places in this order. A stop that breaks a limit is left out."""
    here, now = (trip.start_lat, trip.start_lng), to_minutes(trip.start_time)
    money, end = trip.budget, to_minutes(trip.end_time)
    stops, skipped = [], []
    for place in places:
        stop = visit(place, here, now)
        reason = problem(stop, money, end)
        if reason:
            skipped.append({"name": place.name, "reason": reason})
            continue
        stops.append(stop)
        here, now = (place.lat, place.lng), stop["leave"]
        money -= stop["cost"]
```

- The same three limits as before: closing time, end time and money.
- A stop that breaks a limit is left out with a reason.

## Expected output

- Without a key: a plan from our own planner with the label Demo answer
- With a key: a plan with the label Gemini answer and a reason for every stop
- The cost never goes over the budget, even if the AI makes a mistake

![Part 14 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Demo answer is still showing with a key | The file must be named `.env`, not `.env.txt`. Restart the server and read the terminal. |
| `404` from Gemini | The model name is old. Choose a current one and change `GEMINI_MODEL` in `.env`. |
| The key was uploaded to GitHub | Delete that key in Google AI Studio immediately and make a new one. |

## Quick quiz

1. Why do we check the plan again in Python?

   <details><summary>Answer</summary>An AI can make mistakes with time and money.</details>

2. What does the schema do?

   <details><summary>Answer</summary>It tells the AI the exact shape of the JSON answer.</details>

3. Why do we not send the start point to the AI?

   <details><summary>Answer</summary>It may show where the user lives.</details>

---

Next: [Part 15](../part-15/README.md)
