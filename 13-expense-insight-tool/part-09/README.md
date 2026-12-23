# Part 09: Edit, delete and validation

**Project:** Personal Expense Insight Tool | **Day 9 of 20** | Slides: `lesson-09.pptx` | Task: `TASK.txt`

## Goal

Complete the CRUD features and refuse amounts of zero or less.

After this part you can:

- Edit a saved row
- Delete safely with a confirm page
- Write your own validation rule

## The idea in simple words

CRUD is like a contact on your phone: you create it, read it, update the number, and delete it. Before deleting, the phone asks if you are sure.

- **CRUD:** Create, Read, Update, Delete: the four basic actions on data.
- **Validation:** Checking data before it is saved.
- **Messages:** One-time notes such as `Expense updated` shown on the next page.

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

1. Add `clean_amount` to `ExpenseForm`.
2. Write the `expense_update` and `expense_delete` views.
3. Add both URLs.
4. Create `confirm_delete.html`.
5. Show messages in `base.html`.

## Files in this part

| File | Status |
|---|---|
| `expenses/forms.py` | changed |
| `expenses/models.py` | changed |
| `expenses/templates/expenses/base.html` | changed |
| `expenses/templates/expenses/confirm_delete.html` | new |
| `expenses/templates/expenses/expense_detail.html` | changed |
| `expenses/urls.py` | changed |
| `expenses/views.py` | changed |

## Code explained

### Your own rule

`expenses/forms.py`

```python
def clean_amount(self):
    amount = self.cleaned_data["amount"]
    if not 0 < amount <= MAX_AMOUNT:
        raise forms.ValidationError(f"Please enter 0.01 to {MAX_AMOUNT} rupees.")
    return amount
```

- The name must be `clean_` plus the field name.
- `ValidationError` shows the text under the field.
- Always return the cleaned value.

### Edit an existing expense

`expenses/views.py`

```python
def expense_update(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    form = ExpenseForm(request.POST or None, instance=expense)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Expense updated.")
        return redirect("expense_detail", pk=expense.pk)
    context = {"form": form, "heading": "Edit expense"}
    return render(request, "expenses/form.html", context)
```

- `instance=expense` fills the form with old data.
- `save()` changes that row and does not add a new one.

### Delete safely

`expenses/views.py`

```python
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk)
    if request.method == "POST":
        expense.delete()
        messages.success(request, "Expense deleted.")
        return redirect("expense_list")
    return render(request, "expenses/confirm_delete.html", {"object": expense})
```

- GET only shows the question.
- The row is removed only on POST.

## Expected output

- Edit opens a filled form
- A green message appears after each change
- The form shows an error for amounts of zero or less

![Part 9 output](screenshot.png)

## Common mistakes

| Problem | Fix |
|---|---|
| Editing creates a second expense | Pass `instance=expense` to the form. |
| Field becomes empty after saving | Your `clean_` method must return the value. |
| Deleting works from a plain link | Only delete inside `if request.method == "POST"`. |

## Quick quiz

1. What does CRUD mean?

   <details><summary>Answer</summary>Create, Read, Update, Delete.</details>

2. What does instance= do in a form?

   <details><summary>Answer</summary>It connects the form to an existing row.</details>

3. Why delete only with POST?

   <details><summary>Answer</summary>So a simple link or a web crawler cannot delete data.</details>

---

Next: [Part 10](../part-10/README.md)
