# Part 13: Main logic: two-way matching

**Project:** Online Skill Exchange | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Find students where both sides win, and give each pair a fair score.

After this part you can:

- Compare lists with Python sets
- Use the harmonic mean for a two-way score
- Sort by more than one rule

## The idea in simple words

Swapping skills is like swapping cricket cards. A swap works only if I have a card you want and you have a card I want. If only one side is happy, there is no swap.

- **Set:** A group with no duplicates. `a & b` gives the items in both.
- **Harmonic mean:** 2 x a x b / (a + b). It is 0 when one side is 0.
- **Sort key:** A tuple of rules. Python uses the second rule when the first is equal.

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

Open http://127.0.0.1:8000/matches/ in your browser.

## Build it yourself, step by step

1. Write `services/matcher.py`.
2. Write the `match_list` view and URL.
3. Create `match_list.html`.
4. Add Matches to the menu.
5. Test: teach Python Programming and Excel, and learn Guitar and Photography.

## Files in this part

| File | Status |
|---|---|
| `exchange/services/__init__.py` | new |
| `exchange/services/matcher.py` | new |
| `exchange/static/exchange/style.css` | changed |
| `exchange/templates/exchange/base.html` | changed |
| `exchange/templates/exchange/match_list.html` | new |
| `exchange/urls.py` | changed |
| `exchange/views.py` | changed |

## Code explained

### Fair to both sides

`exchange/services/matcher.py`

```python
def two_way(give, get):
    """Harmonic mean: high only when both sides are high, and 0 when one side is 0."""
    if give + get == 0:
        return 0
    return 2 * give * get / (give + get)
```

- If one side gets nothing, the result is 0.
- A normal average would still give 50%.

### Build the score

`exchange/services/matcher.py`

```python
i_teach = names(me.teaches) & names(person.learns)
they_teach = names(person.teaches) & names(me.learns)
give = share(i_teach, names(person.learns))
get = share(they_teach, names(me.learns))
times = set(me.free_times) & set(person.free_times)
score = 80 * two_way(give, get) + 20 * share(times, me.free_times)
```

- `give` is the part of their wish list that I can teach.
- `get` is the part of my wish list that they can teach.
- Common free times add up to 20 points.

### Best swap first

`exchange/services/matcher.py`

```python
def find_matches(me, people):
    """Two-way matches first. People with nothing to swap are left out."""
    matches = [score_person(me, person) for person in people]
    useful = [m for m in matches if m["i_teach"] or m["they_teach"]]
    return sorted(useful, key=lambda m: (not m["both_ways"], -m["score"]))
```

- People with nothing to swap are removed.
- Two-way swaps come before one-way ones.

## Expected output

- Two-way swaps are at the top with a green badge
- Every match shows who teaches what
- One-way matches have at most 20%

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| No matches are found | Run `seed_demo`, then add more skills to your profile. |
| `ZeroDivisionError` | Return 0 when both sides are 0, before you divide. |
| The page asks for a profile first | This is correct. It needs your two lists. |

## Quick quiz

1. give = 1 and get = 0. What is the two-way value?

   <details><summary>Answer</summary>0, because one side gets nothing.</details>

2. give = 0.5 and get = 1. What is the harmonic mean?

   <details><summary>Answer</summary>2 x 0.5 x 1 / 1.5 = 0.67</details>

3. Why do we not use a normal average?

   <details><summary>Answer</summary>It would give a good score to a swap that helps only one side.</details>

---

Next: [Part 14](../part-14/README.md)
