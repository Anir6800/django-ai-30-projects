# Part 13: Main logic: rank by distance and rating

**Project:** Local Service Finder | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Give every provider a score from 0 to 100, using distance and reviews.

After this part you can:

- Turn two facts into one score
- Make ratings fair with few reviews
- Show the user how the score was made

## The idea in simple words

Choosing a restaurant is the same. One is close but average, another is far but famous. In your head you give points for both and add them.

- **Weighted score:** Each fact gets a share of the points. Here distance has 60 and rating has 40.
- **Fair rating:** One 5-star review is not strong proof, so we mix in three imaginary 3-star reviews.
- **Transparency:** We show the points, so users understand the order.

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

Open http://127.0.0.1:8000/nearby/?category=electrician&max_km=10&lat=23.03&lng=72.578 in your browser.

## Build it yourself, step by step

1. Create the `Review` model and migrate.
2. Add sample reviews to `seed_demo.py` and run it.
3. Write `services/ranking.py`.
4. Use `rank` in `find_nearby`.
5. Show the score and its points in the list.
6. Show reviews on the provider page.

## Files in this part

| File | Status |
|---|---|
| `services_app/admin.py` | changed |
| `services_app/management/commands/seed_demo.py` | changed |
| `services_app/migrations/0003_review.py` | new |
| `services_app/models.py` | changed |
| `services_app/services/nearby.py` | changed |
| `services_app/services/ranking.py` | new |
| `services_app/templates/services_app/nearby.html` | changed |
| `services_app/templates/services_app/provider_detail.html` | changed |
| `services_app/templates/services_app/provider_list.html` | changed |
| `services_app/views.py` | changed |

## Code explained

### A fair rating

`services_app/services/ranking.py`

```python
def fair_rating(stars):
    """Adds three imaginary 3-star reviews, so one single 5-star review does not win."""
    return (sum(stars) + 3 * 3) / (len(stars) + 3)
```

- One 5-star review gives 3.5, not 5.
- Many good reviews move the number closer to 5.

### Points for near and good

`services_app/services/ranking.py`

```python
def score(km, max_km, stars):
    near = DISTANCE_POINTS * (1 - km / max_km)
    good = RATING_POINTS * (fair_rating(stars) - 1) / 4  # 1 star = 0 points, 5 stars = 40
    return {"near_points": round(near), "rating_points": round(good),
            "score": round(near) + round(good)}
```

- 0 km gives all 60 points. The maximum distance gives 0.
- 1 star gives 0 points and 5 stars give 40.

### Sort by score

`services_app/services/ranking.py`

```python
def rank(results, max_km):
    for result in results:
        result.update(score(result["km"], max_km, result["provider"].star_list()))
    return sorted(results, key=lambda result: (-result["score"], result["km"]))
```

- The minus sign puts the highest score first.
- If two scores are equal, the nearer one wins.

## Expected output

- The electrician Bright Spark Electric is first with a score of 79
- Each result shows points for distance and rating
- Sample reviews have a clear Sample review badge

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `ZeroDivisionError` | A provider can have no reviews. The three imaginary reviews solve this. |
| The worst provider is first | Sort with a minus sign: `-result["score"]`. |
| The page makes too many database queries | Add `prefetch_related("reviews")`. |

## Quick quiz

1. What is the fair rating of one 5-star review?

   <details><summary>Answer</summary>3.5, because (5 + 9) / 4 = 3.5.</details>

2. How many points does a provider at 0 km get for distance?

   <details><summary>Answer</summary>60.</details>

3. Why do we show the points to the user?

   <details><summary>Answer</summary>So the order is easy to understand and trust.</details>

---

Next: [Part 14](../part-14/README.md)
