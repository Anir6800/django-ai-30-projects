# Part 13: Main logic: match food with recipes

**Project:** AI Food Recipe Finder | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Compare the food at home with every recipe, hide unsafe recipes and show the best matches first.

After this part you can:

- Clean the words a user types
- Use a hard filter for diet and allergies
- Calculate and sort by a match percentage

## The idea in simple words

You open the fridge and then the recipe book. First you skip every page you must not eat. Then you tick what you already have. The page with the most ticks wins.

- **Index:** A dictionary where every name points to one food: dahi, curd and yogurt.
- **Hard filter:** A rule that removes a recipe completely. A high score cannot bring it back.
- **Match score:** Food you have, divided by food the recipe needs, times 100.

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

Open http://127.0.0.1:8000/find/ in your browser.

## Build it yourself, step by step

1. Write `services/finder.py` one function at a time.
2. Create `FindForm` with ingredients and time.
3. Write the `find` view and URL.
4. Create `find.html` and `_result.html`.
5. Test with `rice, onions, carrot, peas, dahi`.

## Files in this part

| File | Status |
|---|---|
| `recipes/forms.py` | changed |
| `recipes/services/__init__.py` | new |
| `recipes/services/finder.py` | new |
| `recipes/templates/recipes/_result.html` | new |
| `recipes/templates/recipes/base.html` | changed |
| `recipes/templates/recipes/find.html` | new |
| `recipes/templates/recipes/home.html` | changed |
| `recipes/urls.py` | changed |
| `recipes/views.py` | changed |

## Code explained

### One name for each food

`recipes/services/finder.py`

```python
def main_names(names, index):
    """Changes every other name to the main name: dahi becomes yogurt."""
    foods = {name: find_food(name, index) for name in names}
    return {food.name if food else name for name, food in foods.items()}
```

- The user may type dahi, the recipe may say yogurt.
- Both become yogurt before we compare.

### Safety comes first

`recipes/services/finder.py`

```python
def reason_to_hide(recipe, names, index, diet, allergies):
    foods = [find_food(name, index) for name in names]
    known = [food for food in foods if food]
    level = max([LEVEL[recipe.diet]] + [LEVEL[food.diet] for food in known])
    if level > LEVEL[diet]:
        return "diet"
    if set(allergies) & {a for food in known for a in split_names(food.allergens)}:
        return "allergy"
    if allergies and len(known) < len(foods):
        return "unknown"  # we cannot check this recipe, so we do not show it
    return ""
```

- The strictest food decides the diet of the recipe.
- With an allergy, a recipe with an unknown food is hidden too.

### Score and missing food

`recipes/services/finder.py`

```python
    results.append({
        "id": recipe.pk, "title": recipe.title, "minutes": recipe.minutes,
        "score": round(100 * len(found) / len(need)),
        "have": sorted(found), "missing": sorted(need - have),
    })
results.sort(key=lambda r: (-r["score"], len(r["missing"]), r["minutes"]))
```

- `found` is need and have together.
- Salt, water and oil are not counted, because you always have them.

## Expected output

- `rice, onions, carrot, peas, dahi` gives Vegetable Pulao 67% first
- Green names are at home, `buy` names are missing
- The last line tells how many recipes are hidden and why

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `onions` is not found | Try the name without the last s. See `find_food`. |
| Every recipe gets a high score | Remove staples from both sides before you compare. |
| `division by zero` | Skip recipes with no matching food before you divide. |

## Quick quiz

1. A recipe needs 6 foods and you have 4. What is the score?

   <details><summary>Answer</summary>67%</details>

2. Why is allergy a hard filter and not a lower score?

   <details><summary>Answer</summary>Because a 90% match can still be dangerous for the user.</details>

3. What does need - have give?

   <details><summary>Answer</summary>The food you still have to buy.</details>

---

Next: [Part 14](../part-14/README.md)
