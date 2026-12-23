# Part 13: Main logic: score the films

**Project:** Movie Mood Recommendation App | **Day 13 of 21** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Compare every film with the user's wishes, give it a score and explain the reasons.

After this part you can:

- Give each wish a weight
- Turn points into a percentage
- Write a reason for every point

## The idea in simple words

You ask a friend for a film: funny, in Hindi, not too long. She thinks about each wish and says: this one fits all three, that one fits two. Our program counts in the same way.

- **Weight:** Mood counts 40 points, genre 25, language 20 and time 15.
- **Possible points:** We count only the wishes that the user really chose.
- **Explainable:** Every point has a reason that a person can check.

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

Open http://127.0.0.1:8000/pick/ in your browser.

## Build it yourself, step by step

1. Write `score_movie` in `services/picker.py`.
2. Add `pick_movies`.
3. Create `PickForm` with moods, genre, language and time.
4. Write the `pick` view and URL.
5. Create `pick.html` and `_result.html`.
6. Test: Funny and Relaxing, Comedy, Hindi, up to 2 hours.

## Files in this part

| File | Status |
|---|---|
| `movies/forms.py` | changed |
| `movies/services/__init__.py` | new |
| `movies/services/picker.py` | new |
| `movies/static/movies/style.css` | changed |
| `movies/templates/movies/_result.html` | new |
| `movies/templates/movies/base.html` | changed |
| `movies/templates/movies/home.html` | changed |
| `movies/templates/movies/pick.html` | new |
| `movies/urls.py` | changed |
| `movies/views.py` | changed |

## Code explained

### Mood and genre points

`movies/services/picker.py`

```python
points, possible, reasons = 0, 0, []
if moods:
    possible += MOOD_POINTS
    shared = [mood for mood in moods if mood in movie.mood_list()]
    points += MOOD_POINTS * len(shared) / len(moods)
    if shared:
        reasons.append(f"Fits your mood: {', '.join(shared)}")
if genre:
    possible += GENRE_POINTS
    if movie.genre == genre:
        points += GENRE_POINTS
        reasons.append(f"{movie.get_genre_display()}, as you asked")
```

- Two moods chosen and one found gives half of the 40 points.
- `possible` grows only for chosen wishes.

### Time and the final score

`movies/services/picker.py`

```python
if max_minutes:
    possible += TIME_POINTS
    if movie.minutes <= max_minutes:
        points += TIME_POINTS
        reasons.append(f"{movie.minutes} minutes, inside your limit of {max_minutes}")
return (round(100 * points / possible) if possible else 0), reasons
```

- A film inside the limit gets all 15 points.
- Without any wish the score is 0, so we never divide by zero.

### Leave out watched films

`movies/services/picker.py`

```python
for movie in movies:
    if movie.pk in watched_ids:
        continue
    score, reasons = score_movie(movie, **wishes)
    if score:
```

- Watched films are never picked again.
- Films with 0 points are not shown.

## Expected output

- The best film comes first with its percentage
- Every film shows one or more reasons
- Watched films are not in the list

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `division by zero` | The user chose nothing. Check `possible` before you divide. |
| `'<=' not supported between int and str` | Use `TypedChoiceField` with `coerce=int`, so 120 is a number. |
| A watched film comes again | Collect the ids of watched films and skip them. |

## Quick quiz

1. A user chooses only a mood. What is the biggest number of points?

   <details><summary>Answer</summary>40, and 40 of 40 is shown as 100%.</details>

2. Why do we show reasons?

   <details><summary>Answer</summary>So the user can understand and trust the result.</details>

3. Why do we not remove films with another language?

   <details><summary>Answer</summary>They can still fit the mood. They only get a lower score.</details>

---

Next: [Part 14](../part-14/README.md)
