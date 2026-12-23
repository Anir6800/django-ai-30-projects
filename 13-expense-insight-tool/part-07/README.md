# Part 07: List and detail pages

**Project:** Personal Expense Insight Tool | **Day 7 of 20** | Slides: `lesson-07.pptx` | Task: `TASK.txt`

## Goal

Read expenses from the database and show them on a list page and a detail page.

After this part you can:

- Read rows with the ORM
- Use a number in the URL
- Return a proper 404 page when nothing is found

## The idea in simple words

A list page is a menu card and a detail page is the full description of one dish. The dish number (pk) tells the kitchen which one you want.

- **ORM:** Django's way to talk to the database using Python, not SQL.
- **Primary key (pk):** A unique number for every row.
- **404:** The web's answer for `this page does not exist`.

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

Open http://127.0.0.1:8000/expenses/ in your browser.

## Build it yourself, step by step

1. Write `expense_list` and `expense_detail` in `views.py`.
2. Add two paths to `urls.py`.
3. Create `expense_list.html` and `expense_detail.html`.
4. Add a Expenses link to the menu.

## Files in this part

| File | Status |
|---|---|
| `expenses/templates/expenses/base.html` | changed |
| `expenses/templates/expenses/expense_detail.html` | new |
| `expenses/templates/expenses/expense_list.html` | new |
| `expenses/templates/expenses/home.html` | changed |
| `expenses/urls.py` | changed |
| `expenses/views.py` | changed |

## Code explained

### Two database views

`expenses/views.py`

```python
def expense_list(request):
    context = {"expenses": Expense.objects.all()}
    return render(request, "expenses/expense_list.html", context)


def expense_detail(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    context = {"expense": expense}
```

- `objects.all()` reads every expense.
- `get_object_or_404` finds one expense or shows a 404.

### A URL with a number

`expenses/urls.py`

```python
path("expenses/", views.expense_list, name="expense_list"),
path("expenses/<int:pk>/", views.expense_detail, name="expense_detail"),
```

- `<int:pk>` accepts only whole numbers.
- The number is passed to the view as `pk`.

### Show each expense

`expenses/templates/expenses/expense_list.html`

```html
{% for expense in expenses %}
<div class="col-md-6">
  <div class="card h-100">
    <div class="card-body">
      <h2 class="h5 mb-1">{{ expense.note }}</h2>
      <p class="text-secondary mb-2">
        <strong class="text-dark">Rs. {{ expense.amount|floatformat:"2g" }}</strong>
        | {{ expense.get_category_display }} | {{ expense.date|date:"d M Y" }}
      </p>
```

- The loop makes one card for every row.
- `{% url %}` builds the link with the row's number.

## Expected output

- `/expenses/` shows eight expense cards
- Read more opens one expense
- `/expenses/999/` shows Page not found

![Part 7 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| The list is empty | Run `python manage.py seed_demo`. |
| `NoReverseMatch` | Pass the number: `{% url 'expense_detail' expense.pk %}`. |
| `expense_detail() got an unexpected keyword` | The name in `<int:pk>` and in the function must match. |

## Quick quiz

1. What does objects.all() return?

   <details><summary>Answer</summary>A QuerySet with every row.</details>

2. Why use get_object_or_404?

   <details><summary>Answer</summary>To show a 404 page instead of crashing when a row is missing.</details>

3. When is {% empty %} used?

   <details><summary>Answer</summary>When the list in a for loop has no items.</details>

---

Next: [Part 08](../part-08/README.md)
