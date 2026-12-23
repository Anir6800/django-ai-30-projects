# Part 14: Machine learning: predict the busy hours

**Project:** Smart Parking Slot Finder | **Day 14 of 20** | Slides: `lesson-14.pptx` | Task: `TASK.txt`

## Goal

Learn from past data how full a parking area will be, and test which method is better.

After this part you can:

- Predict with a simple average
- Write a small machine learning method (KNN) yourself
- Compare two methods in a fair test

## The idea in simple words

To guess how busy the canteen is on Monday at 1, you remember similar days and take the middle. KNN does the same with numbers.

- **KNN:** K nearest neighbours. Find the k most similar past examples and take their average.
- **Training and test data:** Learn from old days, then test on other days. Never test on the same data.
- **Average error:** How far the predictions are from the truth. A smaller number is better.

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

Open http://127.0.0.1:8000/areas/1/busy/ in your browser.

## Build it yourself, step by step

1. Create the `HourRecord` model and migrate.
2. Add 28 days of made-up past data to `seed_demo.py`.
3. Write both methods in `services/predict.py`.
4. Write `compare_methods`.
5. Show the busy hours with coloured bars.
6. This project needs no AI key. Everything runs on your computer.

## Files in this part

| File | Status |
|---|---|
| `parking/admin.py` | changed |
| `parking/management/commands/seed_demo.py` | changed |
| `parking/migrations/0004_hour_record.py` | new |
| `parking/models.py` | changed |
| `parking/services/predict.py` | new |
| `parking/static/parking/style.css` | changed |
| `parking/templates/parking/area_busy.html` | new |
| `parking/templates/parking/area_detail.html` | changed |
| `parking/urls.py` | changed |
| `parking/views.py` | changed |

## Code explained

### How similar are two hours?

`parking/services/predict.py`

```python
def difference(record, weekday, hour):
    """0 means the same kind of hour. A bigger number means less similar."""
    is_weekend, was_weekend = weekday >= 5, record.date.weekday() >= 5
    return abs(record.hour - hour) + (3 if is_weekend != was_weekend else 0)
```

- One hour earlier or later adds 1.
- A weekday and a weekend day are very different, so we add 3.

### The KNN method

`parking/services/predict.py`

```python
def nearest_neighbours(records, weekday, hour, k=9):
    """KNN: the average of the k most similar hours."""
    similar = sorted(records, key=lambda record: difference(record, weekday, hour))
    return mean([record.percent for record in similar[:k]])
```

- Sort all past hours by similarity.
- Take the first 9 and calculate their average.

### A fair exam

`parking/services/predict.py`

```python
def compare_methods(records):
    """An exam: learn from the older days, predict the last 7 days, measure the error."""
    days = sorted({record.date for record in records})
    exam_days = set(days[-EXAM_DAYS:])
    lessons = [record for record in records if record.date not in exam_days]
    exam = [record for record in records if record.date in exam_days]
    return {
        name: round(mean([
            abs(method(lessons, r.date.weekday(), r.hour) - r.percent) for r in exam
        ]), 1)
        for name, method in METHODS.items()
    }
```

- The last 7 days are the exam. The methods never see them before.
- The error is the average distance from the true percent.

## Expected output

- Each area shows 17 bars, from 6:00 to 22:00
- The badge shows which method made the prediction
- Your own new area shows `Not enough past data yet`

![Part 14 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The error is 0 | You tested on the same data that you learned from. |
| `ZeroDivisionError` | The list of records is empty. Check for enough past data first. |
| Sunday looks the same as Monday | Add the weekend rule to `difference`. |

## Quick quiz

1. What does K mean in KNN?

   <details><summary>Answer</summary>The number of similar examples that we use.</details>

2. Why do we keep 7 days for the exam?

   <details><summary>Answer</summary>A fair test needs data that the method has not seen.</details>

3. Predicted 70%, true 80%. What is the error?

   <details><summary>Answer</summary>10 points.</details>

---

Next: [Part 15](../part-15/README.md)
