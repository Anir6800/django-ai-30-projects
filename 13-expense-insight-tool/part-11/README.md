# Part 11: Private data for each user

**Project:** Personal Expense Insight Tool | **Day 11 of 20** | Slides: `lesson-11.pptx` | Task: `TASK.txt`

## Goal

Connect every expense to its owner, so users can see and change only their own data.

After this part you can:

- Add a ForeignKey
- Filter data by the logged-in user
- Stop users from editing other people's data

## The idea in simple words

Think of lockers in a college. Everyone uses the same room, but your key opens only your own locker.

- **ForeignKey:** A link from one table to another. One user can have many expenses.
- **Authorization:** Checking what you are allowed to do, after we know who you are.
- **Custom QuerySet:** Your own reusable filter, such as `visible_to(user)`.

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

1. Add the `owner` field to `Expense`.
2. Add `ExpenseQuerySet` with `visible_to`.
3. Run `makemigrations` and `migrate`.
4. Set the owner in `expense_create`.
5. Use `owner=request.user` in edit and delete.
6. Show a Mine or Sample badge.

## Files in this part

| File | Status |
|---|---|
| `expenses/admin.py` | changed |
| `expenses/management/commands/seed_demo.py` | changed |
| `expenses/migrations/0002_expense_owner.py` | new |
| `expenses/models.py` | changed |
| `expenses/templates/expenses/expense_detail.html` | changed |
| `expenses/templates/expenses/expense_list.html` | changed |
| `expenses/views.py` | changed |

## Code explained

### One rule, used everywhere

`expenses/models.py`

```python
class ExpenseQuerySet(models.QuerySet):
    def visible_to(self, user):
        """Users see only their own expenses. Guests see the samples."""
        if user.is_authenticated:
            return self.filter(owner=user)
        return self.filter(owner=None)
```

- A user sees only rows with their own name.
- Guests see the samples, which have no owner.
- Every page uses this same rule.

### Save the owner

`expenses/views.py`

```python
def expense_create(request):
    form = ExpenseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        expense = form.save(commit=False)
        expense.owner = request.user
        expense.save()
        messages.success(request, "Expense added.")
        return redirect("expense_detail", pk=expense.pk)
```

- `commit=False` makes the object but does not save it yet.
- We set the owner from the login, never from the form.

### Block other users

`expenses/views.py`

```python
def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk, owner=request.user)
    form = ExpenseForm(request.POST or None, instance=expense)
```

- The search includes `owner=request.user`.
- Other users get a 404, so they do not even learn that the expense exists.

## Expected output

- A guest sees 8 samples with a grey badge
- A new user sees an empty list, because it is their own notebook
- Another user cannot open your expense

![Part 11 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| `NOT NULL constraint failed` | Use `null=True` because sample expenses have no owner. |
| The list is empty after login | This is correct. Add your first expense. Tomorrow you will import many at once. |
| Only the buttons are hidden | Hiding is not security. Check the owner in the view too. |

## Quick quiz

1. Authentication or authorization: which one checks permission?

   <details><summary>Answer</summary>Authorization.</details>

2. Why use commit=False?

   <details><summary>Answer</summary>To add the owner before saving.</details>

3. Is hiding the Edit button enough?

   <details><summary>Answer</summary>No. The view must also check the owner.</details>

---

Next: [Part 12](../part-12/README.md)
