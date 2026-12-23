# Part 13: Main logic: week plan and shopping list

**Project:** Digital Recipe Notebook | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Plan meals for a week and add all ingredients into one shopping list with the right amounts.

After this part you can:

- Change amounts for more or fewer people
- Convert units before adding
- Group equal items in a dictionary

## The idea in simple words

Three cooks give you three slips: 2 spoons, half a cup and 100 ml of oil. You cannot add spoons to cups. First change everything to ml, then add. Our code does the same.

- **Scaling:** Amount x people you cook for / people in the recipe.
- **Base unit:** One common unit for adding: g for weight, ml for volume.
- **Grouping:** A dictionary keeps one total for each food.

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

Open http://127.0.0.1:8000/plan/ in your browser.

## Build it yourself, step by step

1. Create the `PlannedMeal` model and migrate.
2. Write `services/shopping.py`.
3. Write `services/plan.py` for the seven days.
4. Create `PlanForm`, the views and URLs.
5. Create `plan.html` with form, week and list.
6. Plan Vegetable Pulao for 6 and Lemon Rice for 4.

## Files in this part

| File | Status |
|---|---|
| `notebook/admin.py` | changed |
| `notebook/forms.py` | changed |
| `notebook/migrations/0003_planned_meal.py` | new |
| `notebook/models.py` | changed |
| `notebook/services/__init__.py` | new |
| `notebook/services/plan.py` | new |
| `notebook/services/shopping.py` | new |
| `notebook/templates/notebook/base.html` | changed |
| `notebook/templates/notebook/home.html` | changed |
| `notebook/templates/notebook/plan.html` | new |
| `notebook/urls.py` | changed |
| `notebook/views.py` | changed |

## Code explained

### Scale, convert, add

`notebook/services/shopping.py`

```python
def combine(meals):
    totals = {}
    for meal in meals:
        for item in meal.recipe.ingredients.all():
            kind, size = UNITS[item.unit]
            amount = item.amount * size * meal.servings / meal.recipe.servings
            key = (word_key(item.name), kind)
            row = totals.setdefault(key, {"name": item.name, "total": 0, "recipes": []})
            row["total"] += amount
```

- 1 cup for 2 people becomes 2 cups for 4 people.
- The key is the food and its kind, so onion and onions are added together.

### Show a useful amount

`notebook/services/shopping.py`

```python
def show_amount(total, kind):
    """Changes g, ml or pieces into an amount that is easy to buy or measure."""
    if kind == "count":
        return str(ceil(total))  # nobody can buy half an onion
    if kind == "weight":
        return f"{nice(total / 1000)} kg" if total >= 1000 else f"{ceil(total)} g"
    if total >= 60:
        return f"{nice(total / 240)} cup ({ceil(total)} ml)"
    if total >= 15:
        return f"{nice(total / 15)} tbsp"
    return f"{nice(total / 5)} tsp"
```

- Pieces are rounded up. Nobody can buy half an onion.
- `nice` rounds up to the next quarter, so 0.44 cup becomes 0.5 cup.

### Find Monday

`notebook/services/plan.py`

```python
def week_start(text):
    """Monday of the given week. Wrong or missing text means this week."""
    try:
        day = date.fromisoformat(text)
        if not 2000 <= day.year <= 2100:
            raise ValueError
    except ValueError:
        day = timezone.localdate()
    return day - timedelta(days=day.weekday())
```

- `weekday()` is 0 for Monday and 6 for Sunday.
- Wrong text in the address does not crash the page.

## Expected output

- Pulao for 6 and Lemon Rice for 4 need 5 cups of rice
- Next to each food you see which dishes need it
- Previous week and Next week change the plan

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The amount does not change with servings | Multiply by `meal.servings` and divide by `recipe.servings`. |
| Onion is on the list twice | Compare the `word_key`, not the full name. Check the unit too. |
| Rice is there in g and in cups | This is expected. A cup of rice and a cup of flour have different weights, so we do not guess. |

## Quick quiz

1. A recipe for 2 needs 200 g paneer. How much for 6?

   <details><summary>Answer</summary>600 g</details>

2. Why do we convert before adding?

   <details><summary>Answer</summary>Because 1 cup + 1 tbsp is not 2 of anything.</details>

3. How many ml are 2 cups in our app?

   <details><summary>Answer</summary>480 ml</details>

---

Next: [Part 14](../part-14/README.md)
