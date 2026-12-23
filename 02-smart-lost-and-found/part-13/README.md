# Part 13: Main logic: the match score

**Project:** Smart Lost-and-Found Matcher | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Compare lost and found items with plain Python and show the best matches with reasons.

After this part you can:

- Turn text into a set of words
- Give points for each kind of match
- Sort results from best to worst

## The idea in simple words

Imagine a clerk who gives marks like a teacher: words 25, category 20, colour 15, place 15, photo 15 and date 10. The report with the most marks comes first.

- **Weighted score:** Important clues get more points. Here words and category count most.
- **Set of words:** Words without duplicates. `a & b` gives the words in both reports.
- **XOR and bit_count:** Counts how many of the 64 photo answers are different.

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

Open http://127.0.0.1:8000/items/ in your browser.

## Build it yourself, step by step

1. Write `services/matcher.py`.
2. Start with `compare_words` and test it in the shell.
3. Add place, date and photo.
4. Join everything in `compare`.
5. Write the `item_matches` view and URL.
6. Create `matches.html`.

## Files in this part

| File | Status |
|---|---|
| `lostfound/services/matcher.py` | new |
| `lostfound/templates/lostfound/item_detail.html` | changed |
| `lostfound/templates/lostfound/matches.html` | new |
| `lostfound/urls.py` | changed |
| `lostfound/views.py` | changed |

## Code explained

### Compare the words

`lostfound/services/matcher.py`

```python
def compare_words(lost, found):
    a, b = get_words(lost), get_words(found)
    return len(a & b) / min(len(a), len(b)) if a and b else 0
```

- Common words such as `with` do not count.
- If the shorter report has 8 words and 4 are shared, the result is 0.5.

### Compare the dates

`lostfound/services/matcher.py`

```python
def compare_dates(lost, found):
    days = (found.date - lost.date).days
    if days < -1:  # found before it was lost, so it is another item
        return 0
    return max(0, 1 - abs(days) / 14)
```

- An item found before it was lost gets 0.
- Each extra day takes away one fourteenth, so 14 days gives 0.

### Add up the points

`lostfound/services/matcher.py`

```python
points = sum(WEIGHTS[name] * value for name, value in parts.items())
possible = sum(WEIGHTS[name] for name in parts)
reasons = [
    {"name": name, "percent": round(100 * value)} for name, value in parts.items()
]
return {"score": round(100 * points / possible), "reasons": reasons}
```

- Without a photo, `possible` is 85 and not 100. So nobody loses points for a missing photo.
- The reasons are shown on the page, so users can judge for themselves.

## Expected output

- Report a lost blue bottle with `samples/lost_bottle.jpg`
- The blue bottle with a star sticker comes first
- Small bars show the reason for every match

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Every item matches | Check that you skip items of the same kind and use a minimum score. |
| `invalid literal for int() with base 16` | Compare photos only when both items have a `photo_hash`. |
| The score is higher than 100 | Every part must be between 0 and 1 before you multiply it. |

## Quick quiz

1. Why do we not count words like with and the?

   <details><summary>Answer</summary>They are in most reports, so they tell us nothing.</details>

2. What happens when one item has no photo?

   <details><summary>Answer</summary>The photo part is skipped and the score uses the other parts.</details>

3. Does a score of 90% prove who the owner is?

   <details><summary>Answer</summary>No. It is only a hint. A person must check.</details>

---

Next: [Part 14](../part-14/README.md)
