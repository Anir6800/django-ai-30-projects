# Part 13: Main logic: find suspicious signs

**Project:** Fake Product Review Detector | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Check a review with clear rules in plain Python and show the reason for every point.

After this part you can:

- Write small rule functions
- Find copied text with TF-IDF and cosine similarity
- Explain a score to the user

## The idea in simple words

Think of a cricket umpire. One small doubt does not mean the player is out. The umpire looks at every sign, adds them up and can explain the decision.

- **Rule:** A simple test, such as `three or more exclamation marks`. Each rule adds points.
- **TF-IDF:** Gives every word a weight. Rare words count more than common words.
- **Cosine similarity:** Compares two texts. 1 means the same words and 0 means no common word.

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

Open http://127.0.0.1:8000/check/ in your browser.

## Build it yourself, step by step

1. Write `services/similarity.py` with TF-IDF and cosine.
2. Write `services/rules.py` with 7 small rules.
3. Create `CheckForm` and the `check_review` view.
4. Create `check.html` and `_result.html`.
5. Add a Check this review button.
6. Test with both LumaDesk Lamp reviews that look the same.

## Files in this part

| File | Status |
|---|---|
| `reviews/forms.py` | changed |
| `reviews/services/rules.py` | new |
| `reviews/services/similarity.py` | new |
| `reviews/templates/reviews/_result.html` | new |
| `reviews/templates/reviews/base.html` | changed |
| `reviews/templates/reviews/check.html` | new |
| `reviews/templates/reviews/review_detail.html` | changed |
| `reviews/urls.py` | changed |
| `reviews/views.py` | changed |

## Code explained

### Run all the rules

`reviews/services/rules.py`

```python
def find_signs(text, rating, other_texts):
    """Returns the suspicious signs in one review."""
    signs = [
        check_repeats(text), check_capitals(text), check_marks(text),
        check_sales(text), check_short(text, rating), check_rating(text, rating),
        check_copy(text, other_texts),
    ]
    return [sign for sign in signs if sign]
```

- Every rule is one small function.
- A rule returns nothing when the review looks fine.

### One rule: repeated words

`reviews/services/rules.py`

```python
def check_repeats(text):
    counts = Counter(word for word in get_words(text) if word not in SMALL_WORDS)
    word, times = counts.most_common(1)[0] if counts else ("", 0)
    if times >= 3:
        return make_sign("Repeated word", 25, f'The word "{word}" is used {times} times.')
```

- `Counter` counts every word.
- Small words such as `the` are skipped.
- The reason is written in simple English.

### Compare two reviews

`reviews/services/similarity.py`

```python
def cosine(a, b):
    """1 means the same words. 0 means no common word."""
    dot = sum(weight * b.get(word, 0) for word, weight in a.items())
    size = math.sqrt(sum(x * x for x in a.values()) * sum(x * x for x in b.values()))
    return dot / size if size else 0
```

- `dot` grows when both texts share important words.
- Dividing by the size makes long and short texts fair.
- 80% or more similar counts as copied.

## Expected output

- The LumaDesk Lamp review shows the sign `Copied text`
- Every sign shows its points and its reason
- A normal review says that no warning sign was found

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Every review is a copy | Remove the review itself from the list with `.exclude(pk=review.pk)`. |
| `division by zero` | Handle an empty text in `cosine`. |
| The score is more than 100 | Use `min(100, ...)` when you add the points. |

## Quick quiz

1. What does cosine similarity 1 mean?

   <details><summary>Answer</summary>Both texts use the same words in the same proportion.</details>

2. Why do we skip words like the and is?

   <details><summary>Answer</summary>They are in almost every text and tell us nothing.</details>

3. Why do we say signs and not proof?

   <details><summary>Answer</summary>An honest person can also write a short or excited review.</details>

---

Next: [Part 14](../part-14/README.md)
