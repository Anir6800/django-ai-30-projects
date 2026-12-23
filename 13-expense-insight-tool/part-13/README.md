# Part 13: Main logic: compare months and find unusual spending

**Project:** Personal Expense Insight Tool | **Day 13 of 20** | Slides: `lesson-13.pptx` | Task: `TASK.txt`

## Goal

Compare a month with the month before, check the budgets and find unusual expenses.

After this part you can:

- Add up money for each category
- Calculate a change in percent
- Find a value that is far from the usual

## The idea in simple words

Your mother knows the usual price of vegetables. If one bill is two times higher, she notices it at once. We teach the computer the same habit.

- **Budget:** The most money you want to spend on one category in a month.
- **Percent change:** `(new - old) / old * 100`. From 100 to 150 is +50%.
- **Unusual:** More than 2 times the average of your other expenses in that category.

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

Open http://127.0.0.1:8000/insights/ in your browser.

## Build it yourself, step by step

1. Create the `Budget` model and migrate.
2. Write `services/insights.py`.
3. Create `MonthForm` and `BudgetForm`.
4. Write the `budgets` and `insights` views.
5. Create `insights.html` and `_result.html`.
6. Set a food budget of 2500 and look at November 2026.

## Files in this part

| File | Status |
|---|---|
| `expenses/forms.py` | changed |
| `expenses/migrations/0003_budget.py` | new |
| `expenses/models.py` | changed |
| `expenses/services/insights.py` | new |
| `expenses/templates/expenses/_result.html` | new |
| `expenses/templates/expenses/base.html` | changed |
| `expenses/templates/expenses/insights.html` | new |
| `expenses/urls.py` | changed |
| `expenses/views.py` | changed |

## Code explained

### Money for each category

`expenses/services/insights.py`

```python
def totals(expenses, month):
    """Money spent in one month for each category."""
    result = defaultdict(int)
    for expense in expenses:
        if (expense.date.year, expense.date.month) == (month.year, month.month):
            result[expense.category] += expense.amount
    return result
```

- `defaultdict(int)` starts every category at 0.
- Only expenses of the chosen month are added.

### Percent, but never divide by zero

`expenses/services/insights.py`

```python
def percent(part, whole):
    return round(part / whole * 100) if whole else None
```

- The first month has no month before.
- Then we return `None` and the page says so.

### Find unusual expenses

`expenses/services/insights.py`

```python
others = len(group) - 1
if others < MIN_OTHERS or expense.date.replace(day=1) != month:
    continue
usual = (whole - expense.amount) / others
if expense.amount > UNUSUAL_TIMES * usual:
    found.append({
        "note": expense.note, "category": expense.get_category_display(),
        "amount": float(expense.amount), "usual": round(float(usual)),
    })
```

- The expense is compared with the average of all others.
- With fewer than 3 others we stay silent, because we do not know what is usual.

## Expected output

- November is 41% higher than October
- `Winter jacket` is shown as unusual
- Food is over the budget of 2500

![Part 13 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `ZeroDivisionError` | Check that the old total is not 0 before you divide. |
| The month list is empty | Import `samples/expenses.csv` with this account first. |
| `Object of type Decimal is not JSON serializable` | Change money to `float` only at the end, when the calculation is finished. |

## Quick quiz

1. What is the change from 200 to 250 in percent?

   <details><summary>Answer</summary>+25%.</details>

2. Why do we need 3 other expenses?

   <details><summary>Answer</summary>With one or two we cannot know what is usual.</details>

3. Is unusual spending always bad?

   <details><summary>Answer</summary>No. A jacket for winter can be a good reason. The app only shows it.</details>

---

Next: [Part 14](../part-14/README.md)
